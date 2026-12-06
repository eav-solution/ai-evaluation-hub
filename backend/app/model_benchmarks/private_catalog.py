"""Owner-run benchmark results, recorded by run configuration.

To record a result:
1. Add a RunConfiguration if this model/precision/engine/harness combination is new.
2. Add a PrivateBenchmarkResult for (configuration, benchmark).
3. Bump `last_updated_at` (no result may have run_at after it).
Never delete records: results of archived models stay and show under Older models.
"""

from datetime import date

from app.model_benchmarks.catalog import CATALOG
from app.model_benchmarks.types import PrivateBenchmarkCatalog
from app.model_benchmarks.validation import validate_private_catalog

PRIVATE_CATALOG = PrivateBenchmarkCatalog(
    last_updated_at=date(2026, 12, 5),
    configurations=(),
    results=(),
)

validate_private_catalog(PRIVATE_CATALOG, CATALOG)
