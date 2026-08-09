from __future__ import annotations

import importlib.util
from typing import Any


OPTIONAL_ENGINES = {
    "statsmodels": {
        "package": "statsmodels",
        "extra": "econometrics",
        "supports": [
            "HAC/Newey-West covariance through statsmodels OLS",
            "state-space and Kalman-filter model families",
            "VAR and structural time-series scaffolds",
        ],
    },
    "numpy": {
        "package": "numpy",
        "extra": "econometrics",
        "supports": ["array backend for larger macro panels"],
    },
    "scipy": {
        "package": "scipy",
        "extra": "econometrics",
        "supports": ["optimization, filtering, and distribution utilities"],
    },
    "sentence_transformers": {
        "package": "sentence_transformers",
        "extra": "text-embeddings",
        "supports": ["Sentence-BERT style policy-document embeddings"],
    },
    "transformers": {
        "package": "transformers",
        "extra": "text-embeddings",
        "supports": ["FinBERT or macro-finance language-model sentiment pipelines"],
    },
    "juliacall": {
        "package": "juliacall",
        "extra": "julia-bridge",
        "supports": ["optional bridge to Julia macroeconometrics packages"],
    },
}

FRONTIER_ENGINE_PATHS = {
    "large_bayesian_var": {
        "current_status": "scaffold",
        "recommended_engine": "statsmodels or external Bayesian VAR package",
        "next_step": "Add Minnesota-prior BVAR estimation and rolling forecast evaluation.",
    },
    "tvp_svar_stochastic_volatility": {
        "current_status": "scaffold",
        "recommended_engine": "Julia/R/Matlab Bayesian state-space implementation",
        "next_step": "Connect a Gibbs sampler or particle/MCMC state-space backend.",
    },
    "favar_high_dimensional_information": {
        "current_status": "scaffold",
        "recommended_engine": "numpy/scipy/statsmodels",
        "next_step": "Add PCA factor extraction and VAR impulse-response comparison.",
    },
    "dynamic_factor_nowcast": {
        "current_status": "implemented_lightweight",
        "recommended_engine": "statsmodels state-space dynamic factor models",
        "next_step": "Benchmark the lightweight Kalman factor against a full state-space dynamic-factor backend.",
    },
    "macro_text_embeddings": {
        "current_status": "implemented_lightweight",
        "recommended_engine": "sentence-transformers or transformers/FinBERT",
        "next_step": "Validate local or cloud embedding scores against hand-coded FOMC language and market-event surprises.",
    },
}


def optional_engine_status() -> dict[str, Any]:
    engines = {}
    for name, metadata in OPTIONAL_ENGINES.items():
        package = metadata["package"]
        engines[name] = {
            **metadata,
            "available": importlib.util.find_spec(package) is not None,
        }
    return {
        "engines": engines,
        "frontier_engine_paths": FRONTIER_ENGINE_PATHS,
        "install_examples": {
            "econometrics": 'python -m pip install -e ".[econometrics]"',
            "text_embeddings": 'python -m pip install -e ".[text-embeddings]"',
            "julia_bridge": 'python -m pip install -e ".[julia-bridge]"',
        },
    }
