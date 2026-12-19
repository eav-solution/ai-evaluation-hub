from datetime import date, timedelta

import pytest

from app.model_benchmarks.types import (
    Availability,
    ModelRecord,
    PrivateBenchmarkCatalog,
    PrivateBenchmarkResult,
    RunConfiguration,
    PriceState,
    PricingBand,
    TokenPrice,
    WeightsStatus,
)
from app.model_benchmarks.validation import (
    APPROVED_PROVIDER_IDS,
    HISTORY_ONLY_PROVIDER_IDS,
    validate_catalog,
    validate_private_catalog,
)
from model_benchmark_fixtures import CATALOG_DATE, HISTORY_ONLY_IDS, PROVIDER_IDS, make_reported_pricing, make_source, make_valid_catalog


def _replace_model(catalog, index, model):
    models = (*catalog.models[:index], model, *catalog.models[index + 1 :])
    return catalog.model_copy(update={"models": models})


def _replace_first_model_pricing(catalog, pricing):
    return _replace_model(catalog, 0, catalog.models[0].model_copy(update={"pricing": pricing}))


def test_accepts_the_valid_synthetic_catalog():
    catalog = make_valid_catalog()

    validate_catalog(catalog)

    assert {provider.id for provider in catalog.providers} == (
        APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS
    )
    assert set(PROVIDER_IDS) == APPROVED_PROVIDER_IDS
    assert set(HISTORY_ONLY_IDS) == HISTORY_ONLY_PROVIDER_IDS


def _history_only_model(*, archived_at=CATALOG_DATE):
    template = make_valid_catalog().models[0]
    return template.model_copy(
        update={
            "id": "mistral-7b",
            "display_name": "Mistral 7B",
            "provider_id": "mistral",
            "release_date": date(2023, 9, 27),
            "pricing": template.pricing.model_copy(
                update={"source": make_source("mistral", "pricing")}
            ),
            "specification_source": make_source("mistral", "model-card"),
            "archived_at": archived_at,
        }
    )


def test_history_only_provider_with_only_archived_models_skips_tier_lineup():
    catalog = make_valid_catalog()

    validate_catalog(catalog.model_copy(update={"models": (*catalog.models, _history_only_model())}))


def test_history_only_provider_model_must_be_archived():
    catalog = make_valid_catalog()
    invalid = catalog.model_copy(
        update={"models": (*catalog.models, _history_only_model(archived_at=None))}
    )

    with pytest.raises(
        ValueError, match="history-only provider 'mistral' model 'mistral-7b' must be archived"
    ):
        validate_catalog(invalid)


def test_rejects_release_before_chatgpt_launch():
    catalog = make_valid_catalog()
    early = catalog.models[0].model_copy(update={"release_date": date(2022, 11, 29)})

    with pytest.raises(ValueError, match="released before 2022-11-30"):
        validate_catalog(_replace_model(catalog, 0, early))


def test_accepts_release_on_chatgpt_launch_day():
    catalog = make_valid_catalog()
    launch_day = catalog.models[0].model_copy(update={"release_date": date(2022, 11, 30)})

    validate_catalog(_replace_model(catalog, 0, launch_day))


def _archive_benchmark(catalog):
    benchmark = catalog.benchmarks[0].model_copy(update={"archived_at": CATALOG_DATE})
    return catalog.model_copy(update={"benchmarks": (benchmark, *catalog.benchmarks[1:])})


def test_rejects_current_model_score_on_archived_benchmark():
    invalid = _archive_benchmark(make_valid_catalog())

    with pytest.raises(
        ValueError,
        match="current model 'openai-frontier' has a score on archived benchmark 'synthetic-reasoning'",
    ):
        validate_catalog(invalid)


def test_accepts_archived_model_score_on_archived_benchmark():
    catalog = _archive_benchmark(make_valid_catalog())
    archived = catalog.models[0].model_copy(update={"archived_at": CATALOG_DATE})
    replacement = catalog.models[0].model_copy(update={"id": "openai-frontier-current"})
    valid = _replace_model(catalog, 0, archived).model_copy(
        update={
            "models": (archived, *catalog.models[1:], replacement),
            "scores": tuple(s for s in catalog.scores if s.model_id == archived.id),
        }
    )

    validate_catalog(valid)


def test_rejects_wrong_provider_set():
    catalog = make_valid_catalog()
    invalid_provider = catalog.providers[-1].model_copy(update={"id": "unapproved"})
    invalid = catalog.model_copy(update={"providers": (*catalog.providers[:-1], invalid_provider)})

    with pytest.raises(ValueError, match="approved provider IDs"):
        validate_catalog(invalid)


@pytest.mark.parametrize(
    ("name", "build_invalid", "message"),
    [
        (
            "provider",
            lambda catalog: catalog.model_copy(
                update={"providers": (catalog.providers[0], *catalog.providers)}
            ),
            "duplicate provider ID",
        ),
        (
            "model",
            lambda catalog: _replace_model(
                catalog,
                1,
                catalog.models[1].model_copy(update={"id": catalog.models[0].id}),
            ),
            "duplicate model ID",
        ),
        (
            "benchmark",
            lambda catalog: catalog.model_copy(
                update={"benchmarks": (catalog.benchmarks[0], catalog.benchmarks[0])}
            ),
            "duplicate benchmark ID",
        ),
        (
            "score key",
            lambda catalog: catalog.model_copy(update={"scores": (catalog.scores[0], *catalog.scores)}),
            "duplicate score key",
        ),
    ],
)
def test_rejects_duplicate_catalog_keys(name, build_invalid, message):
    invalid = build_invalid(make_valid_catalog())

    with pytest.raises(ValueError, match=message):
        validate_catalog(invalid)


def test_rejects_duplicate_benchmark_display_names():
    catalog = make_valid_catalog()
    duplicate_name = catalog.benchmarks[0].model_copy(
        update={"id": "synthetic-reasoning-alternate"}
    )
    invalid = catalog.model_copy(
        update={"benchmarks": (*catalog.benchmarks, duplicate_name)}
    )

    with pytest.raises(ValueError, match="duplicate benchmark display name"):
        validate_catalog(invalid)


def test_rejects_a_provider_missing_a_tier():
    catalog = make_valid_catalog()
    invalid = catalog.model_copy(
        update={"models": tuple(model for model in catalog.models if model.id != "openai-lite")}
    )

    with pytest.raises(ValueError, match="at least one model in every tier"):
        validate_catalog(invalid)


def test_accepts_a_second_model_in_a_tier():
    catalog = make_valid_catalog()
    extra_model = catalog.models[0].model_copy(update={"id": "openai-extra"})

    validate_catalog(catalog.model_copy(update={"models": (*catalog.models, extra_model)}))


def test_rejects_repeated_tier_that_leaves_a_gap():
    catalog = make_valid_catalog()
    repeated_tier = catalog.models[1].model_copy(update={"tier": catalog.models[0].tier})
    invalid = _replace_model(catalog, 1, repeated_tier)

    with pytest.raises(ValueError, match="at least one model in every tier"):
        validate_catalog(invalid)


def test_rejects_a_model_reused_for_two_tier_records():
    catalog = make_valid_catalog()
    reused_model = catalog.models[1].model_copy(
        update={"id": catalog.models[0].id, "tier": catalog.models[1].tier}
    )
    invalid = _replace_model(catalog, 1, reused_model)

    with pytest.raises(ValueError, match="duplicate model ID"):
        validate_catalog(invalid)


@pytest.mark.parametrize("field", ["display_name", "tier_reason"])
def test_rejects_blank_model_identifying_text(field):
    catalog = make_valid_catalog()
    invalid_model = catalog.models[0].model_copy(update={field: " "})
    invalid = _replace_model(catalog, 0, invalid_model)

    with pytest.raises(ValueError, match="must not be blank"):
        validate_catalog(invalid)


def test_rejects_model_released_after_catalog_verification():
    catalog = make_valid_catalog()
    future_model = catalog.models[0].model_copy(
        update={"release_date": catalog.last_verified_at + timedelta(days=1)}
    )
    invalid = _replace_model(catalog, 0, future_model)

    with pytest.raises(ValueError, match="release date"):
        validate_catalog(invalid)


@pytest.mark.parametrize(
    ("name", "build_invalid", "message"),
    [
        (
            "provider",
            lambda catalog: _replace_model(
                catalog,
                0,
                catalog.models[0].model_copy(update={"provider_id": "unknown"}),
            ),
            "unknown provider",
        ),
        (
            "model",
            lambda catalog: catalog.model_copy(
                update={
                    "scores": (
                        catalog.scores[0].model_copy(update={"model_id": "unknown"}),
                        *catalog.scores[1:],
                    )
                }
            ),
            "unknown model",
        ),
        (
            "benchmark",
            lambda catalog: catalog.model_copy(
                update={
                    "scores": (
                        catalog.scores[0].model_copy(update={"benchmark_id": "unknown"}),
                        *catalog.scores[1:],
                    )
                }
            ),
            "unknown benchmark",
        ),
    ],
)
def test_rejects_unknown_catalog_references(name, build_invalid, message):
    invalid = build_invalid(make_valid_catalog())

    with pytest.raises(ValueError, match=message):
        validate_catalog(invalid)


def test_rejects_score_outside_its_benchmark_range():
    catalog = make_valid_catalog()
    invalid_score = catalog.scores[0].model_copy(update={"value": 100.1})
    invalid = catalog.model_copy(update={"scores": (invalid_score, *catalog.scores[1:])})

    with pytest.raises(ValueError, match="outside benchmark range"):
        validate_catalog(invalid)


def test_rejects_score_from_a_competitor_source():
    catalog = make_valid_catalog()
    score = catalog.scores[0]
    invalid_source = score.source.model_copy(update={"provider_id": "anthropic"})
    invalid_score = score.model_copy(update={"source": invalid_source})
    invalid = catalog.model_copy(update={"scores": (invalid_score, *catalog.scores[1:])})

    with pytest.raises(ValueError, match="score source provider"):
        validate_catalog(invalid)


def test_rejects_score_without_a_source_as_a_value_error():
    catalog = make_valid_catalog()
    invalid_score = catalog.scores[0].model_copy(update={"source": None})
    invalid = catalog.model_copy(update={"scores": (invalid_score, *catalog.scores[1:])})

    with pytest.raises(ValueError, match="score source is required"):
        validate_catalog(invalid)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("meaning", " ", "benchmark information"),
        ("dataset_and_edition", " ", "benchmark information"),
        ("scoring_method", " ", "benchmark information"),
        ("interpretation", " ", "benchmark information"),
        ("standard_conditions", (), "standard conditions"),
        ("limitations", (), "limitations"),
    ],
)
def test_rejects_incomplete_benchmark_information(field, value, message):
    catalog = make_valid_catalog()
    invalid_info = catalog.benchmarks[0].info.model_copy(update={field: value})
    invalid_benchmark = catalog.benchmarks[0].model_copy(update={"info": invalid_info})
    invalid = catalog.model_copy(update={"benchmarks": (invalid_benchmark,)})

    with pytest.raises(ValueError, match=message):
        validate_catalog(invalid)


@pytest.mark.parametrize("field", ["published_at", "verified_at"])
def test_rejects_source_dates_after_catalog_verification(field):
    catalog = make_valid_catalog()
    invalid_source = catalog.scores[0].source.model_copy(
        update={field: catalog.last_verified_at + timedelta(days=1)}
    )
    invalid_score = catalog.scores[0].model_copy(update={"source": invalid_source})
    invalid = catalog.model_copy(update={"scores": (invalid_score, *catalog.scores[1:])})

    with pytest.raises(ValueError, match="source .* date"):
        validate_catalog(invalid)


def test_rejects_source_verified_before_it_was_published():
    catalog = make_valid_catalog()
    source = catalog.scores[0].source
    invalid_source = source.model_copy(update={"verified_at": source.published_at - timedelta(days=1)})
    invalid_score = catalog.scores[0].model_copy(update={"source": invalid_source})
    invalid = catalog.model_copy(update={"scores": (invalid_score, *catalog.scores[1:])})

    with pytest.raises(ValueError, match="verification date is before its published date"):
        validate_catalog(invalid)


def test_rejects_benchmark_source_published_after_its_first_score():
    catalog = make_valid_catalog()
    benchmark = catalog.benchmarks[0]
    late_source = benchmark.official_source.model_copy(
        update={"published_at": catalog.scores[0].source.published_at + timedelta(days=1)}
    )
    invalid = catalog.model_copy(
        update={"benchmarks": (benchmark.model_copy(update={"official_source": late_source}),)}
    )

    with pytest.raises(ValueError, match="after its earliest score source"):
        validate_catalog(invalid)


def test_rejects_osworld_2_1_score_without_subset_scoring_or_harness():
    catalog = make_valid_catalog()
    benchmark = catalog.benchmarks[0].model_copy(update={"id": "osworld-2-1"})
    scores = tuple(score.model_copy(update={"benchmark_id": "osworld-2-1"}) for score in catalog.scores)
    invalid = catalog.model_copy(update={"benchmarks": (benchmark,), "scores": scores})

    with pytest.raises(ValueError, match="must state one of Harness, Scoring, Subset"):
        validate_catalog(invalid)


def test_rejects_cached_input_price_above_input_price():
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    band = pricing.bands[0].model_copy(
        update={"cached_input": TokenPrice(status=PriceState.REPORTED, usd_per_million=2.0)}
    )
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (band,)}))

    with pytest.raises(ValueError, match="cached input price .* exceeds its input price"):
        validate_catalog(invalid)


@pytest.mark.parametrize(
    ("weights_status", "availability"),
    [
        (WeightsStatus.OPEN_WEIGHT, Availability.OFFICIAL_API),
        (WeightsStatus.CLOSED, Availability.OFFICIAL_API_AND_WEIGHTS),
    ],
)
def test_rejects_weights_status_that_contradicts_availability(weights_status, availability):
    catalog = make_valid_catalog()
    invalid_model = catalog.models[0].model_copy(
        update={"weights_status": weights_status, "availability": availability}
    )
    invalid = _replace_model(catalog, 0, invalid_model)

    with pytest.raises(ValueError, match="weights status .* contradicts availability"):
        validate_catalog(invalid)


def test_rejects_weights_only_model_without_not_applicable_pricing():
    catalog = make_valid_catalog()
    invalid_model = catalog.models[0].model_copy(
        update={"availability": Availability.OFFICIAL_WEIGHTS}
    )
    invalid = _replace_model(catalog, 0, invalid_model)

    with pytest.raises(ValueError, match="weights-only.*not_applicable"):
        validate_catalog(invalid)


def test_accepts_weights_only_model_with_not_applicable_pricing():
    catalog = make_valid_catalog()
    not_applicable_pricing = catalog.models[0].pricing.model_copy(
        update={"status": PriceState.NOT_APPLICABLE}
    )
    valid_model = catalog.models[0].model_copy(
        update={
            "weights_status": WeightsStatus.OPEN_WEIGHT,
            "availability": Availability.OFFICIAL_WEIGHTS,
            "pricing": not_applicable_pricing,
        }
    )
    valid = _replace_model(catalog, 0, valid_model)

    validate_catalog(valid)


def test_accepts_open_weight_api_and_weights_model_with_reported_pricing():
    catalog = make_valid_catalog()
    valid_model = catalog.models[0].model_copy(
        update={
            "weights_status": WeightsStatus.OPEN_WEIGHT,
            "availability": Availability.OFFICIAL_API_AND_WEIGHTS,
            "pricing": make_reported_pricing("openai"),
        }
    )
    valid = _replace_model(catalog, 0, valid_model)

    validate_catalog(valid)


def test_accepts_open_weight_api_and_weights_model_with_not_reported_pricing():
    catalog = make_valid_catalog()
    valid_model = catalog.models[0].model_copy(
        update={
            "weights_status": WeightsStatus.OPEN_WEIGHT,
            "availability": Availability.OFFICIAL_API_AND_WEIGHTS,
        }
    )
    valid = _replace_model(catalog, 0, valid_model)

    validate_catalog(valid)


@pytest.mark.parametrize(
    "availability",
    [Availability.OFFICIAL_API, Availability.OFFICIAL_API_AND_WEIGHTS],
)
def test_rejects_not_applicable_pricing_for_api_capable_model(availability):
    catalog = make_valid_catalog()
    not_applicable_pricing = catalog.models[0].pricing.model_copy(
        update={"status": PriceState.NOT_APPLICABLE}
    )
    invalid_model = catalog.models[0].model_copy(
        update={"availability": availability, "pricing": not_applicable_pricing}
    )
    invalid = _replace_model(catalog, 0, invalid_model)

    with pytest.raises(ValueError, match="not_applicable pricing.*weights-only"):
        validate_catalog(invalid)


@pytest.mark.parametrize("status", [PriceState.NOT_REPORTED, PriceState.NOT_APPLICABLE])
def test_rejects_non_reported_pricing_bands(status):
    catalog = make_valid_catalog()
    price = TokenPrice(status=status)
    band = PricingBand(
        band_id="unexpected",
        label="Unexpected",
        condition="Synthetic invalid pricing",
        input=price,
        cached_input=price,
        output=price,
    )
    invalid_pricing = catalog.models[0].pricing.model_copy(
        update={"status": status, "bands": (band,)}
    )
    invalid_model = catalog.models[0].model_copy(
        update={
            "availability": (
                Availability.OFFICIAL_WEIGHTS
                if status is PriceState.NOT_APPLICABLE
                else catalog.models[0].availability
            ),
            "pricing": invalid_pricing,
        }
    )
    invalid = _replace_model(catalog, 0, invalid_model)

    with pytest.raises(ValueError, match="must not define price bands"):
        validate_catalog(invalid)


@pytest.mark.parametrize("status", [PriceState.NOT_REPORTED, PriceState.NOT_APPLICABLE])
@pytest.mark.parametrize(
    "metadata",
    [{"source_currency": "USD"}, {"source_amount_per_million": 0.9}],
)
def test_rejects_non_reported_price_with_conversion_metadata(status, metadata):
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    non_reported_price = TokenPrice(status=status, **metadata)
    invalid_band = pricing.bands[0].model_copy(update={"cached_input": non_reported_price})
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (invalid_band,)}))

    with pytest.raises(ValueError, match="not-reported price"):
        validate_catalog(invalid)


def test_rejects_specification_source_from_a_different_provider():
    catalog = make_valid_catalog()
    invalid_source = catalog.models[0].specification_source.model_copy(
        update={"provider_id": "anthropic"}
    )
    invalid_model = catalog.models[0].model_copy(update={"specification_source": invalid_source})
    invalid = _replace_model(catalog, 0, invalid_model)

    with pytest.raises(ValueError, match="specification source provider"):
        validate_catalog(invalid)


def test_rejects_pricing_source_from_a_different_provider():
    catalog = make_valid_catalog()
    invalid_source = catalog.models[0].pricing.source.model_copy(update={"provider_id": "anthropic"})
    invalid_pricing = catalog.models[0].pricing.model_copy(update={"source": invalid_source})
    invalid = _replace_first_model_pricing(catalog, invalid_pricing)

    with pytest.raises(ValueError, match="pricing source provider"):
        validate_catalog(invalid)


@pytest.mark.parametrize("status", [PriceState.NOT_REPORTED, PriceState.NOT_APPLICABLE])
def test_rejects_non_reported_price_with_a_numeric_value(status):
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    non_reported_price = TokenPrice(status=status, usd_per_million=1.0)
    invalid_band = pricing.bands[0].model_copy(update={"cached_input": non_reported_price})
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (invalid_band,)}))

    with pytest.raises(ValueError, match="not-reported price"):
        validate_catalog(invalid)


def test_accepts_complete_reported_pricing():
    catalog = make_valid_catalog()
    valid = _replace_first_model_pricing(catalog, make_reported_pricing("openai"))

    validate_catalog(valid)


def test_accepts_complete_non_usd_conversion():
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    converted_price = TokenPrice(
        status=PriceState.REPORTED,
        usd_per_million=1.0,
        source_amount_per_million=0.9,
        source_currency="EUR",
    )
    converted_band = pricing.bands[0].model_copy(update={"input": converted_price})
    converted_pricing = pricing.model_copy(
        update={
            "bands": (converted_band,),
            "exchange_rate_source": make_source("openai", "exchange-rate"),
        }
    )
    valid = _replace_first_model_pricing(catalog, converted_pricing)

    validate_catalog(valid)


def test_rejects_reported_pricing_without_a_source():
    catalog = make_valid_catalog()
    invalid_pricing = make_reported_pricing("openai").model_copy(update={"source": None})
    invalid = _replace_first_model_pricing(catalog, invalid_pricing)

    with pytest.raises(ValueError, match="reported pricing source"):
        validate_catalog(invalid)


def test_rejects_reported_pricing_without_bands():
    catalog = make_valid_catalog()
    invalid_pricing = make_reported_pricing("openai").model_copy(update={"bands": ()})
    invalid = _replace_first_model_pricing(catalog, invalid_pricing)

    with pytest.raises(ValueError, match="reported pricing bands"):
        validate_catalog(invalid)


@pytest.mark.parametrize(
    ("base_flags", "message"),
    [((False,), "exactly one base band"), ((True, True), "exactly one base band")],
)
def test_rejects_reported_pricing_without_exactly_one_base_band(base_flags, message):
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    base_band = pricing.bands[0]
    bands = tuple(
        base_band.model_copy(update={"band_id": f"band-{index}", "is_base": is_base})
        for index, is_base in enumerate(base_flags)
    )
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": bands}))

    with pytest.raises(ValueError, match=message):
        validate_catalog(invalid)


@pytest.mark.parametrize("field", ["input", "output"])
def test_rejects_reported_pricing_without_reported_input_or_output(field):
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    invalid_band = pricing.bands[0].model_copy(
        update={field: TokenPrice(status=PriceState.NOT_REPORTED)}
    )
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (invalid_band,)}))

    with pytest.raises(ValueError, match=f"reported {field} price"):
        validate_catalog(invalid)


def test_rejects_duplicate_pricing_band_ids():
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    duplicate_band = pricing.bands[0].model_copy(update={"is_base": False})
    invalid = _replace_first_model_pricing(
        catalog,
        pricing.model_copy(update={"bands": (pricing.bands[0], duplicate_band)}),
    )

    with pytest.raises(ValueError, match="duplicate pricing band ID"):
        validate_catalog(invalid)


def test_rejects_blank_pricing_band_conditions():
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    invalid_band = pricing.bands[0].model_copy(update={"condition": " "})
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (invalid_band,)}))

    with pytest.raises(ValueError, match="pricing band condition"):
        validate_catalog(invalid)


def test_rejects_non_usd_conversion_without_original_amount():
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    converted_price = TokenPrice(
        status=PriceState.REPORTED,
        usd_per_million=1.0,
        source_currency="EUR",
    )
    invalid_band = pricing.bands[0].model_copy(update={"input": converted_price})
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (invalid_band,)}))

    with pytest.raises(ValueError, match="original currency and amount"):
        validate_catalog(invalid)


def test_rejects_non_usd_conversion_without_exchange_rate_source():
    catalog = make_valid_catalog()
    pricing = make_reported_pricing("openai")
    converted_price = TokenPrice(
        status=PriceState.REPORTED,
        usd_per_million=1.0,
        source_amount_per_million=0.9,
        source_currency="EUR",
    )
    invalid_band = pricing.bands[0].model_copy(update={"input": converted_price})
    invalid = _replace_first_model_pricing(catalog, pricing.model_copy(update={"bands": (invalid_band,)}))

    with pytest.raises(ValueError, match="exchange-rate source"):
        validate_catalog(invalid)


def _with_archived(catalog, archived_at, model_id="openai-lite", extra=False):
    lite = next(m for m in catalog.models if m.id == model_id)
    # model_validate (not model_copy) so the field is checked against the real schema
    update = {"id": f"{model_id}-old"} if extra else {}
    old = ModelRecord.model_validate({**lite.model_dump(), **update, "archived_at": archived_at})
    if extra:
        return catalog.model_copy(update={"models": (*catalog.models, old)})
    return _replace_model(catalog, catalog.models.index(lite), old)


def test_archived_model_does_not_count_toward_the_tier_lineup():
    with pytest.raises(ValueError, match="at least one model in every tier"):
        validate_catalog(_with_archived(make_valid_catalog(), CATALOG_DATE))


def test_archived_model_alongside_a_current_one_is_valid():
    validate_catalog(_with_archived(make_valid_catalog(), CATALOG_DATE, extra=True))


def test_rejects_archived_before_release():
    catalog = make_valid_catalog()
    lite = next(m for m in catalog.models if m.id == "openai-lite")
    invalid = _with_archived(catalog, lite.release_date - timedelta(days=1), extra=True)
    with pytest.raises(ValueError, match="archived before its release date"):
        validate_catalog(invalid)


def test_rejects_archived_after_catalog_verification():
    catalog = make_valid_catalog()
    invalid = _with_archived(catalog, catalog.last_verified_at + timedelta(days=1), extra=True)
    with pytest.raises(ValueError, match="archived after catalog verification date"):
        validate_catalog(invalid)


def test_archived_on_release_day_is_valid():
    catalog = make_valid_catalog()
    lite = next(m for m in catalog.models if m.id == "openai-lite")
    validate_catalog(_with_archived(catalog, lite.release_date, extra=True))


def test_rejects_benchmark_archived_after_catalog_verification():
    catalog = make_valid_catalog()
    late = catalog.benchmarks[0].model_copy(
        update={"archived_at": catalog.last_verified_at + timedelta(days=1)}
    )
    invalid = catalog.model_copy(update={"benchmarks": (late, *catalog.benchmarks[1:])})
    with pytest.raises(ValueError, match="benchmark .* archived after catalog verification date"):
        validate_catalog(invalid)


def _private(public):
    return PrivateBenchmarkCatalog(
        last_updated_at=date(2026, 12, 5),
        configurations=(
            RunConfiguration(
                id="cfg-1",
                model_id=public.models[0].id,
                label="Local",
                precision="bf16",
                engine="vllm",
                harness="lm-eval",
            ),
        ),
        results=(
            PrivateBenchmarkResult(
                configuration_id="cfg-1",
                benchmark_id=public.benchmarks[0].id,
                value=50.0,
                run_at=date(2026, 12, 1),
            ),
        ),
    )


def _with(private, **update):
    return private.model_copy(update=update)


def test_accepts_valid_private_catalog():
    public = make_valid_catalog()
    validate_private_catalog(_private(public), public)


def test_accepts_empty_private_catalog():
    public = make_valid_catalog()
    validate_private_catalog(
        PrivateBenchmarkCatalog(last_updated_at=date(2026, 12, 5), configurations=(), results=()),
        public,
    )


def test_accepts_configuration_of_archived_model():
    public = make_valid_catalog()
    archived = public.models[0].model_copy(update={"archived_at": date(2026, 8, 1)})
    public = _replace_model(public, 0, archived)
    validate_private_catalog(_private(public), public)


def _dup_config(p):
    return _with(p, configurations=p.configurations * 2)


def _bad_model(p):
    return _with(p, configurations=(p.configurations[0].model_copy(update={"model_id": "nope"}),))


def _bad_cfg(p):
    return _with(p, results=(p.results[0].model_copy(update={"configuration_id": "nope"}),))


def _bad_bench(p):
    return _with(p, results=(p.results[0].model_copy(update={"benchmark_id": "nope"}),))


def _dup_result(p):
    return _with(p, results=p.results * 2)


def _range(p):
    return _with(p, results=(p.results[0].model_copy(update={"value": 101.0}),))


def _before_release(p):
    return _with(p, results=(p.results[0].model_copy(update={"run_at": date(2026, 6, 30)}),))


def _late(p):
    return _with(p, results=(p.results[0].model_copy(update={"run_at": date(2026, 12, 6)}),))


@pytest.mark.parametrize(
    ("name", "mutate", "message"),
    [
        ("duplicate config", _dup_config, "duplicate run configuration ID"),
        ("unknown model", _bad_model, "references unknown model"),
        ("unknown configuration", _bad_cfg, "references unknown run configuration"),
        ("unknown benchmark", _bad_bench, "references unknown benchmark"),
        ("duplicate result", _dup_result, "more than one result"),
        ("out of range", _range, "outside benchmark range"),
        ("run after update", _late, "run after private catalog update date"),
        ("run before release", _before_release, "run before the model's release date"),
    ],
)
def test_rejects_invalid_private_catalog(name, mutate, message):
    public = make_valid_catalog()
    with pytest.raises(ValueError, match=message):
        validate_private_catalog(mutate(_private(public)), public)


def test_reports_every_violation_at_once():
    public = make_valid_catalog()
    private = _range(_bad_model(_private(public)))
    with pytest.raises(ValueError) as error:
        validate_private_catalog(private, public)
    assert "references unknown model" in str(error.value)
    assert "outside benchmark range" in str(error.value)
