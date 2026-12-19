from collections.abc import Iterable
from datetime import date

from app.model_benchmarks.types import (
    Availability,
    ModelBenchmarkCatalog,
    ModelPricing,
    ModelTier,
    PrivateBenchmarkCatalog,
    PriceState,
    SourceReference,
    TokenPrice,
    WeightsStatus,
)


APPROVED_PROVIDER_IDS: frozenset[str] = frozenset(
    {
        "openai",
        "anthropic",
        "google",
        "meta",
        "xai",
        "zai",
        "alibaba",
        "deepseek",
        "moonshot",
        "minimax",
    }
)
HISTORY_ONLY_PROVIDER_IDS: frozenset[str] = frozenset({"mistral", "cohere"})
"""Providers whose models appear only as archived history, outside the tier lineup."""
HISTORY_START = date(2022, 11, 30)
"""ChatGPT's launch: no catalog model is released before this date."""
REQUIRED_SETUP_LABELS: dict[str, frozenset[str]] = {
    "osworld-2-1": frozenset({"Subset", "Scoring", "Harness"}),
}
"""Benchmarks whose rows mix subsets or scoring: every score must carry one of these setup labels."""
SOURCE_DATE_EXEMPT_BENCHMARK_IDS: frozenset[str] = frozenset({"codeforces"})
"""Benchmarks whose official source may postdate their first score: providers rated models against
Codeforces contests before CodeElo (the cited source) standardized the method."""
WEIGHTS_AVAILABILITY = frozenset({Availability.OFFICIAL_WEIGHTS, Availability.OFFICIAL_API_AND_WEIGHTS})


def validate_catalog(catalog: ModelBenchmarkCatalog) -> None:
    """Raise ValueError when catalog-wide data invariants are unsafe."""
    _validate_unique_ids(catalog)
    _validate_provider_roster(catalog)
    _validate_model_roster(catalog)
    _validate_benchmarks(catalog)
    _validate_scores(catalog)
    _validate_pricing(catalog)
    _validate_source_dates(catalog)
    _validate_benchmark_source_dates(catalog)
    _validate_weights_status(catalog)


def _validate_unique_ids(catalog: ModelBenchmarkCatalog) -> None:
    _validate_unique_values("provider ID", (provider.id for provider in catalog.providers))
    _validate_unique_values("model ID", (model.id for model in catalog.models))
    _validate_unique_values("benchmark ID", (benchmark.id for benchmark in catalog.benchmarks))
    _validate_unique_values(
        "benchmark display name",
        (benchmark.display_name for benchmark in catalog.benchmarks),
    )
    _validate_unique_values(
        "score key",
        ((score.model_id, score.benchmark_id) for score in catalog.scores),
    )


def _validate_unique_values(label: str, values: Iterable[object]) -> None:
    seen: set[object] = set()
    for value in values:
        if value in seen:
            raise ValueError(f"duplicate {label}: {value!r}")
        seen.add(value)


def _validate_provider_roster(catalog: ModelBenchmarkCatalog) -> None:
    provider_ids = {provider.id for provider in catalog.providers}
    expected = APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS
    if provider_ids != expected:
        missing = ", ".join(sorted(expected - provider_ids)) or "none"
        unexpected = ", ".join(sorted(provider_ids - expected)) or "none"
        raise ValueError(
            "catalog provider IDs must equal approved provider IDs "
            f"(missing: {missing}; unexpected: {unexpected})"
        )


def _validate_model_roster(catalog: ModelBenchmarkCatalog) -> None:
    provider_ids = {provider.id for provider in catalog.providers}
    for model in catalog.models:
        if model.provider_id not in provider_ids:
            raise ValueError(
                f"model {model.id!r} references unknown provider {model.provider_id!r}"
            )
        _validate_non_empty(f"model {model.id!r} display name", model.display_name)
        _validate_non_empty(f"model {model.id!r} tier reason", model.tier_reason)
        if model.release_date < HISTORY_START:
            raise ValueError(f"model {model.id!r} released before {HISTORY_START.isoformat()}")
        if model.provider_id in HISTORY_ONLY_PROVIDER_IDS and model.archived_at is None:
            raise ValueError(
                f"history-only provider {model.provider_id!r} model {model.id!r} must be archived"
            )
        if model.release_date > catalog.last_verified_at:
            raise ValueError(
                f"model {model.id!r} release date is after catalog verification date"
            )
        if model.verified_at > catalog.last_verified_at:
            raise ValueError(
                f"model {model.id!r} verification date is after catalog verification date"
            )
        if model.archived_at is not None:
            if model.archived_at < model.release_date:
                raise ValueError(f"model {model.id!r} archived before its release date")
            if model.archived_at > catalog.last_verified_at:
                raise ValueError(
                    f"model {model.id!r} archived after catalog verification date"
                )
        if model.specification_source is None:
            raise ValueError(f"model {model.id!r} specification source is required")
        if model.specification_source.provider_id != model.provider_id:
            raise ValueError(
                f"model {model.id!r} specification source provider "
                f"{model.specification_source.provider_id!r} does not match "
                f"model provider {model.provider_id!r}"
            )

    for provider_id in sorted(APPROVED_PROVIDER_IDS):
        provider_tiers = {
            model.tier
            for model in catalog.models
            if model.provider_id == provider_id and model.archived_at is None
        }
        if provider_tiers != set(ModelTier):
            tiers = ", ".join(tier.value for tier in sorted(ModelTier, key=str))
            raise ValueError(
                f"provider {provider_id!r} must have at least one model in every tier "
                f"({tiers})"
            )


def _validate_benchmarks(catalog: ModelBenchmarkCatalog) -> None:
    for benchmark in catalog.benchmarks:
        if benchmark.archived_at is not None and benchmark.archived_at > catalog.last_verified_at:
            raise ValueError(
                f"benchmark {benchmark.id!r} archived after catalog verification date"
            )
        if benchmark.minimum > benchmark.maximum:
            raise ValueError(
                f"benchmark {benchmark.id!r} minimum must not exceed its maximum"
            )
        info = benchmark.info
        for field, value in (
            ("meaning", info.meaning),
            ("dataset and edition", info.dataset_and_edition),
            ("scoring method", info.scoring_method),
            ("interpretation", info.interpretation),
        ):
            _validate_non_empty(f"benchmark information {field}", value)
        _validate_non_empty_collection(
            f"benchmark {benchmark.id!r} standard conditions", info.standard_conditions
        )
        _validate_non_empty_collection(
            f"benchmark {benchmark.id!r} limitations", info.limitations
        )


def _validate_scores(catalog: ModelBenchmarkCatalog) -> None:
    models = {model.id: model for model in catalog.models}
    benchmarks = {benchmark.id: benchmark for benchmark in catalog.benchmarks}
    for score in catalog.scores:
        model = models.get(score.model_id)
        if model is None:
            raise ValueError(f"score references unknown model {score.model_id!r}")
        benchmark = benchmarks.get(score.benchmark_id)
        if benchmark is None:
            raise ValueError(f"score references unknown benchmark {score.benchmark_id!r}")
        if model.archived_at is None and benchmark.archived_at is not None:
            raise ValueError(
                f"current model {model.id!r} has a score on archived benchmark {benchmark.id!r}"
            )
        if not benchmark.minimum <= score.value <= benchmark.maximum:
            raise ValueError(
                f"score for model {score.model_id!r} on benchmark {score.benchmark_id!r} "
                f"is outside benchmark range {benchmark.minimum}..{benchmark.maximum}"
            )
        if score.source is None:
            raise ValueError(
                f"score for model {score.model_id!r} on benchmark {score.benchmark_id!r} "
                "score source is required"
            )
        if score.source.provider_id != model.provider_id:
            raise ValueError(
                f"score source provider {score.source.provider_id!r} does not match "
                f"scored model provider {model.provider_id!r}"
            )
        required = REQUIRED_SETUP_LABELS.get(score.benchmark_id)
        if required and not required & {detail.label for detail in score.setup}:
            raise ValueError(
                f"score for model {score.model_id!r} on benchmark {score.benchmark_id!r} "
                f"must state one of {', '.join(sorted(required))} in its setup"
            )


def _validate_pricing(catalog: ModelBenchmarkCatalog) -> None:
    for model in catalog.models:
        pricing = model.pricing
        if pricing.source is None:
            if pricing.status is PriceState.REPORTED:
                raise ValueError(f"model {model.id!r} reported pricing source is required")
            raise ValueError(f"model {model.id!r} pricing source is required")
        if pricing.source.provider_id != model.provider_id:
            raise ValueError(
                f"model {model.id!r} pricing source provider "
                f"{pricing.source.provider_id!r} does not match model provider "
                f"{model.provider_id!r}"
            )
        if (
            model.availability is Availability.OFFICIAL_WEIGHTS
            and pricing.status is not PriceState.NOT_APPLICABLE
        ):
            raise ValueError(
                f"weights-only model {model.id!r} must use not_applicable pricing"
            )
        if (
            pricing.status is PriceState.NOT_APPLICABLE
            and model.availability is not Availability.OFFICIAL_WEIGHTS
        ):
            raise ValueError(
                f"not_applicable pricing for model {model.id!r} is only permitted "
                "for weights-only availability"
            )
        if pricing.status is not PriceState.REPORTED:
            if pricing.bands:
                raise ValueError(
                    f"model {model.id!r} non-reported pricing must not define price bands"
                )
            continue
        _validate_pricing_bands(model.id, pricing)
        if not pricing.bands:
            raise ValueError(f"model {model.id!r} reported pricing bands are required")
        base_band_count = sum(band.is_base for band in pricing.bands)
        if base_band_count != 1:
            raise ValueError(
                f"model {model.id!r} reported pricing requires exactly one base band"
            )
        for band in pricing.bands:
            _validate_reported_price(model.id, band.band_id, "input", band.input)
            _validate_reported_price(model.id, band.band_id, "output", band.output)


def _validate_pricing_bands(model_id: str, pricing: ModelPricing) -> None:
    _validate_unique_values("pricing band ID", (band.band_id for band in pricing.bands))
    for band in pricing.bands:
        _validate_non_empty(
            f"model {model_id!r} pricing band condition for {band.band_id!r}",
            band.condition,
        )
        for label, price in (
            ("input", band.input),
            ("cached input", band.cached_input),
            ("output", band.output),
        ):
            _validate_price_point(model_id, band.band_id, label, price, pricing)
        cached, full = band.cached_input.usd_per_million, band.input.usd_per_million
        if cached is not None and full is not None and cached > full:
            raise ValueError(
                f"model {model_id!r} cached input price in band {band.band_id!r} exceeds its input price"
            )


def _validate_reported_price(
    model_id: str, band_id: str, label: str, price: TokenPrice
) -> None:
    if price.status is not PriceState.REPORTED or price.usd_per_million is None:
        raise ValueError(
            f"model {model_id!r} reported {label} price in band {band_id!r} is required"
        )


def _validate_price_point(
    model_id: str,
    band_id: str,
    label: str,
    price: TokenPrice,
    pricing: ModelPricing,
) -> None:
    location = f"model {model_id!r} {label} price in band {band_id!r}"
    if price.status is PriceState.REPORTED:
        if price.usd_per_million is None:
            raise ValueError(f"{location} reported price requires a USD amount")
    elif (
        price.usd_per_million is not None
        or price.source_amount_per_million is not None
        or price.source_currency is not None
    ):
        raise ValueError(f"{location} not-reported price must not carry a numeric value")

    if price.source_currency and price.source_currency.upper() != "USD":
        if price.source_amount_per_million is None:
            raise ValueError(f"{location} requires original currency and amount for non-USD conversion")
        if pricing.exchange_rate_source is None:
            raise ValueError(f"{location} requires an exchange-rate source for non-USD conversion")


def _validate_source_dates(catalog: ModelBenchmarkCatalog) -> None:
    for location, source in _iter_sources(catalog):
        if source is None:
            raise ValueError(f"{location} source is required")
        _validate_non_empty(f"{location} source title", source.title)
        _validate_non_empty(f"{location} source publisher", source.publisher)
        if source.published_at is not None and source.published_at > catalog.last_verified_at:
            raise ValueError(f"{location} source published date is after catalog verification date")
        if source.verified_at > catalog.last_verified_at:
            raise ValueError(f"{location} source verification date is after catalog verification date")
        if source.published_at is not None and source.verified_at < source.published_at:
            raise ValueError(f"{location} source verification date is before its published date")


def _validate_benchmark_source_dates(catalog: ModelBenchmarkCatalog) -> None:
    """A benchmark's official source cannot be published after a score that already used it."""
    first_score: dict[str, date] = {}
    for score in catalog.scores:
        published = score.source.published_at
        if published is not None and published < first_score.get(score.benchmark_id, date.max):
            first_score[score.benchmark_id] = published
    for benchmark in catalog.benchmarks:
        published = benchmark.official_source.published_at
        first = first_score.get(benchmark.id)
        if (
            published is not None
            and first is not None
            and published > first
            and benchmark.id not in SOURCE_DATE_EXEMPT_BENCHMARK_IDS
        ):
            raise ValueError(
                f"benchmark {benchmark.id!r} official source is published {published.isoformat()}, "
                f"after its earliest score source ({first.isoformat()})"
            )


def _validate_weights_status(catalog: ModelBenchmarkCatalog) -> None:
    for model in catalog.models:
        if (model.availability in WEIGHTS_AVAILABILITY) != (
            model.weights_status is WeightsStatus.OPEN_WEIGHT
        ):
            raise ValueError(
                f"model {model.id!r} weights status {model.weights_status.value!r} contradicts "
                f"availability {model.availability.value!r}"
            )


def _iter_sources(catalog: ModelBenchmarkCatalog) -> Iterable[tuple[str, SourceReference | None]]:
    for model in catalog.models:
        yield (f"model {model.id!r} specification", model.specification_source)
        yield (f"model {model.id!r} pricing", model.pricing.source)
        if model.pricing.exchange_rate_source is not None:
            yield (f"model {model.id!r} exchange rate", model.pricing.exchange_rate_source)
    for benchmark in catalog.benchmarks:
        yield (f"benchmark {benchmark.id!r}", benchmark.official_source)
    for score in catalog.scores:
        yield (
            f"score for model {score.model_id!r} on benchmark {score.benchmark_id!r}",
            score.source,
        )


def _validate_non_empty(label: str, value: str) -> None:
    if not value.strip():
        raise ValueError(f"{label} must not be blank")


def _validate_non_empty_collection(label: str, values: tuple[str, ...]) -> None:
    if not values:
        raise ValueError(f"{label} must not be empty")
    for value in values:
        _validate_non_empty(label, value)


def validate_private_catalog(
    private: PrivateBenchmarkCatalog, public: ModelBenchmarkCatalog
) -> None:
    """Raise one ValueError listing every private-catalog violation."""
    errors: list[str] = []
    release_dates = {model.id: model.release_date for model in public.models}
    benchmarks = {benchmark.id: benchmark for benchmark in public.benchmarks}
    config_release_dates: dict[str, date] = {}
    for config in private.configurations:
        if config.id in config_release_dates:
            errors.append(f"duplicate run configuration ID: {config.id!r}")
        config_release_dates[config.id] = release_dates.get(config.model_id, date.min)
        if config.model_id not in release_dates:
            errors.append(
                f"run configuration {config.id!r} references unknown model {config.model_id!r}"
            )
    seen: set[tuple[str, str]] = set()
    for result in private.results:
        key = (result.configuration_id, result.benchmark_id)
        name = f"result for configuration {key[0]!r} on benchmark {key[1]!r}"
        if key in seen:
            errors.append(f"{name} has more than one result")
        seen.add(key)
        if result.configuration_id not in config_release_dates:
            errors.append(
                f"{name} references unknown run configuration {result.configuration_id!r}"
            )
        elif result.run_at < config_release_dates[result.configuration_id]:
            errors.append(f"{name} has run before the model's release date")
        benchmark = benchmarks.get(result.benchmark_id)
        if benchmark is None:
            errors.append(f"{name} references unknown benchmark {result.benchmark_id!r}")
        elif not benchmark.minimum <= result.value <= benchmark.maximum:
            errors.append(
                f"{name} is outside benchmark range {benchmark.minimum}..{benchmark.maximum}"
            )
        if result.run_at > private.last_updated_at:
            errors.append(f"{name} has run after private catalog update date")
    if errors:
        raise ValueError("\n".join(errors))
