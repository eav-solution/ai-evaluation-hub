from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.model_benchmarks.catalog import CATALOG
from app.model_benchmarks.private_catalog import PRIVATE_CATALOG
from app.model_benchmarks.types import ModelBenchmarkCatalog, PrivateBenchmarkCatalog

router = APIRouter(
    prefix="/api/model-benchmarks",
    tags=["model-benchmarks"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=ModelBenchmarkCatalog)
def get_model_benchmarks() -> ModelBenchmarkCatalog:
    return CATALOG


@router.get("/private", response_model=PrivateBenchmarkCatalog)
def get_private_model_benchmarks() -> PrivateBenchmarkCatalog:
    return PRIVATE_CATALOG
