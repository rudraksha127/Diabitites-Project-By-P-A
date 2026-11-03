"""MIND-DM: Variable-Specific Missingness Masks Module.

Generates mathematically defined observation indicators M(i, t, d) in {0, 1}
while preserving fine-grained clinical missingness states S(i, t, d).
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.canonical_schemas import MissingnessTypology


class MissingnessMaskGenerator:
    """Constructs multivariate observation masks and fine-grained state representations."""

    @staticmethod
    def generate_cgm_mask(
        values: Union[List[Optional[float]], np.ndarray, pd.Series],
        allow_zero: bool = False,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Generate binary mask M and state array S for continuous glucose telemetry.
        
        Args:
            values: Series or array of glucose measurements.
            allow_zero: If False, zero values are treated as missing/sensor failure.
            
        Returns:
            Tuple of:
                - M: Binary indicator array (1 = valid observation, 0 = absent)
                - S: String array of MissingnessTypology states
        """
        vals = np.asarray(values, dtype=object)
        n = len(vals)
        m = np.zeros(n, dtype=np.int32)
        s = np.full(n, MissingnessTypology.SENSOR_GAP.value, dtype=object)

        for i in range(n):
            v = vals[i]
            if v is None or pd.isna(v):
                m[i] = 0
                s[i] = MissingnessTypology.SENSOR_GAP.value
            elif isinstance(v, (int, float, np.number)):
                if not allow_zero and v == 0.0:
                    # Sensor disconnect / zero reading is unphysiological
                    m[i] = 0
                    s[i] = MissingnessTypology.SOURCE_FAILURE.value
                else:
                    m[i] = 1
                    s[i] = MissingnessTypology.PRESENT.value
            else:
                m[i] = 0
                s[i] = MissingnessTypology.UNKNOWN.value

        return m, s

    @staticmethod
    def generate_multivariate_masks(
        df: pd.DataFrame,
        variable_cols: List[str],
        zero_allowed_cols: Optional[List[str]] = None,
    ) -> Dict[str, Dict[str, np.ndarray]]:
        """Generate variable-specific masks for a multivariate DataFrame.
        
        Returns:
            Dictionary mapping variable name to dict with 'mask' (M) and 'state' (S).
        """
        zero_allowed = set(zero_allowed_cols or [])
        res: Dict[str, Dict[str, np.ndarray]] = {}

        for col in variable_cols:
            if col not in df.columns:
                n = len(df)
                res[col] = {
                    "mask": np.zeros(n, dtype=np.int32),
                    "state": np.full(n, MissingnessTypology.STRUCTURALLY_UNAVAILABLE.value, dtype=object),
                }
                continue

            vals = df[col].to_numpy()
            n = len(vals)
            m = np.zeros(n, dtype=np.int32)
            s = np.full(n, MissingnessTypology.NOT_RECORDED.value, dtype=object)
            can_zero = col in zero_allowed

            for i in range(n):
                v = vals[i]
                if v is None or pd.isna(v):
                    m[i] = 0
                    s[i] = MissingnessTypology.NOT_RECORDED.value
                elif isinstance(v, str):
                    v_str = v.strip().lower()
                    if v_str in ["none", "not_measured"]:
                        m[i] = 0
                        s[i] = MissingnessTypology.NOT_MEASURED.value
                    elif v_str in ["?", "unknown"]:
                        m[i] = 0
                        s[i] = MissingnessTypology.UNKNOWN.value
                    elif v_str in ["", "nan", "null"]:
                        m[i] = 0
                        s[i] = MissingnessTypology.NOT_RECORDED.value
                    else:
                        m[i] = 1
                        s[i] = MissingnessTypology.PRESENT.value
                elif isinstance(v, (int, float, np.number)):
                    if not can_zero and v == 0.0:
                        m[i] = 0
                        s[i] = MissingnessTypology.NOT_RECORDED.value
                    else:
                        m[i] = 1
                        s[i] = MissingnessTypology.PRESENT.value
                else:
                    m[i] = 1
                    s[i] = MissingnessTypology.PRESENT.value

            res[col] = {"mask": m, "state": s}

        return res
