from construction.services import predict_cost_multiplier as construction_predict, get_feature_importance as construction_importance

# =========================================================
# WRAPPERS FOR INTERIOR APP
# =========================================================

def predict_cost_multiplier(state, city_type,
                            labor_index=1.2,
                            transport_index=1.1,
                            demand_index=1.3,
                            inflation=0.06,
                            urbanization=48):
    """
    Wrapper around construction AI multiplier.
    Provides defaults since city.py was removed.
    """
    return construction_predict(
        state=state,
        city_type=city_type,
        labor_index=labor_index,
        transport_index=transport_index,
        demand_index=demand_index,
        inflation=inflation,
        urbanization=urbanization
    )


# User-requested alias
ai_multiplyvalue = predict_cost_multiplier


def get_feature_importance():
    """
    Wrapper around construction feature importance.
    """
    return construction_importance()
