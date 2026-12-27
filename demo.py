from pricing import *
def run():
    a=(100,100,1,.05,.2); exact=bsm(*a)
    return {"data":"hypothetical contract, no market quote","bsm_call":exact,"bsm_put":bsm(*a,kind="put"),
            "greeks":greeks(*a),"implied_vol_round_trip":implied_vol(exact,*a[:4]),
            "american_put":crr(*a,kind="put",american=True),
            "convergence":[{"steps":n,"value":crr(*a,steps=n),"error":crr(*a,steps=n)-exact} for n in [10,50,100,250,500,1000]],
            "monte_carlo":antithetic_mc(*a)}

if __name__ == "__main__":
    import json
    print(json.dumps(run(),indent=2,allow_nan=False))
