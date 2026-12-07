"""Record builders shared by the current catalog and the history modules."""

from datetime import date

from app.model_benchmarks.types import (
    ModelPricing,
    PriceState,
    PricingBand,
    SourceReference,
    TokenPrice,
)


def source(
    title: str,
    publisher: str,
    provider_id: str | None,
    url: str,
    published_at: date | None,
    *,
    verified_at: date,
) -> SourceReference:
    return SourceReference(
        title=title,
        publisher=publisher,
        provider_id=provider_id,
        url=url,
        published_at=published_at,
        verified_at=verified_at,
    )


def reported_pricing(
    source: SourceReference,
    input_price: float,
    cached_input_price: float | None,
    output_price: float,
    condition: str = "Standard direct API price per 1 million tokens",
) -> ModelPricing:
    return ModelPricing(
        status=PriceState.REPORTED,
        source=source,
        bands=(
            PricingBand(
                band_id="standard",
                label="Standard",
                condition=condition,
                is_base=True,
                input=TokenPrice(
                    status=PriceState.REPORTED, usd_per_million=input_price
                ),
                cached_input=(
                    TokenPrice(
                        status=PriceState.REPORTED, usd_per_million=cached_input_price
                    )
                    if cached_input_price is not None
                    else TokenPrice(status=PriceState.NOT_REPORTED)
                ),
                output=TokenPrice(
                    status=PriceState.REPORTED, usd_per_million=output_price
                ),
            ),
        ),
    )


def not_reported_pricing(source: SourceReference, note: str) -> ModelPricing:
    return ModelPricing(status=PriceState.NOT_REPORTED, source=source, note=note)


def not_applicable_pricing(source: SourceReference, note: str) -> ModelPricing:
    return ModelPricing(status=PriceState.NOT_APPLICABLE, source=source, note=note)


def reported_pricing_bands(
    source: SourceReference, bands: tuple[PricingBand, ...]
) -> ModelPricing:
    return ModelPricing(status=PriceState.REPORTED, source=source, bands=bands)


def reported_band(
    band_id: str,
    label: str,
    condition: str,
    input_price: float,
    cached_input_price: float | None,
    output_price: float,
    *,
    is_base: bool = False,
) -> PricingBand:
    return PricingBand(
        band_id=band_id,
        label=label,
        condition=condition,
        is_base=is_base,
        input=TokenPrice(status=PriceState.REPORTED, usd_per_million=input_price),
        cached_input=(
            TokenPrice(status=PriceState.REPORTED, usd_per_million=cached_input_price)
            if cached_input_price is not None
            else TokenPrice(status=PriceState.NOT_REPORTED)
        ),
        output=TokenPrice(status=PriceState.REPORTED, usd_per_million=output_price),
    )
