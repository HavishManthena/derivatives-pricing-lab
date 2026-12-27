"""European Black-Scholes-Merton and lattice/Monte Carlo valuation."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

def _check(s,k,t,r,sigma,q,kind):
    if not np.isfinite([s,k,t,r,sigma,q]).all() or min(s,k,t,sigma)<=0 or kind not in ("call","put"):
        raise ValueError("positive spot, strike, expiry and volatility required")

def bsm(s,k,t,r,sigma,q=0.,kind="call"):
    _check(s,k,t,r,sigma,q,kind)
    d1=(np.log(s/k)+(r-q+sigma*sigma/2)*t)/(sigma*np.sqrt(t))
    d2=d1-sigma*np.sqrt(t); sign=1 if kind=="call" else -1
    return float(sign*(s*np.exp(-q*t)*norm.cdf(sign*d1)-k*np.exp(-r*t)*norm.cdf(sign*d2)))

def greeks(s,k,t,r,sigma,q=0.,kind="call"):
    _check(s,k,t,r,sigma,q,kind)
    d1=(np.log(s/k)+(r-q+sigma*sigma/2)*t)/(sigma*np.sqrt(t)); d2=d1-sigma*np.sqrt(t)
    sign=1 if kind=="call" else -1; a=np.exp(-q*t); b=np.exp(-r*t)
    return dict(delta=float(sign*a*norm.cdf(sign*d1)),
                gamma=float(a*norm.pdf(d1)/(s*sigma*np.sqrt(t))),
                vega=float(s*a*norm.pdf(d1)*np.sqrt(t)),
                theta=float(-s*a*norm.pdf(d1)*sigma/(2*np.sqrt(t))+sign*q*s*a*norm.cdf(sign*d1)-sign*r*k*b*norm.cdf(sign*d2)),
                rho=float(sign*k*t*b*norm.cdf(sign*d2)))

def implied_vol(price,s,k,t,r,q=0.,kind="call"):
    _check(s,k,t,r,.2,q,kind)
    a=s*np.exp(-q*t); b=k*np.exp(-r*t)
    low=max(a-b,0) if kind=="call" else max(b-a,0)
    high=a if kind=="call" else b
    if not low<price<high: raise ValueError("price outside strict arbitrage bounds")
    return float(brentq(lambda v:bsm(s,k,t,r,v,q,kind)-price,1e-8,10.))

def crr(s,k,t,r,sigma,q=0.,kind="call",steps=500,american=False):
    _check(s,k,t,r,sigma,q,kind)
    if not isinstance(steps,int) or steps<1: raise ValueError("positive integer steps")
    dt=t/steps; u=np.exp(sigma*np.sqrt(dt)); d=1/u
    p=(np.exp((r-q)*dt)-d)/(u-d)
    if not 0<=p<=1: raise ValueError("no-arbitrage tree probability invalid; increase steps")
    j=np.arange(steps+1); sign=1 if kind=="call" else -1
    value=np.maximum(sign*(s*u**(2*j-steps)-k),0)
    for n in range(steps-1,-1,-1):
        value=np.exp(-r*dt)*(p*value[1:]+(1-p)*value[:-1])
        if american: value=np.maximum(value,sign*(s*u**(2*np.arange(n+1)-n)-k))
    return float(value[0])

def antithetic_mc(s,k,t,r,sigma,q=0.,kind="call",pairs=50000,seed=42):
    _check(s,k,t,r,sigma,q,kind)
    if pairs<2: raise ValueError("at least two pairs")
    z=np.random.default_rng(seed).standard_normal(pairs)
    center=(r-q-sigma*sigma/2)*t; scale=sigma*np.sqrt(t)
    sign=1 if kind=="call" else -1
    payoff=lambda z: np.maximum(sign*(s*np.exp(center+scale*z)-k),0)
    x=np.exp(-r*t)*(payoff(z)+payoff(-z))/2
    se=x.std(ddof=1)/np.sqrt(pairs)
    return {"value":float(x.mean()),"standard_error":float(se),"ci95":[float(x.mean()-1.96*se),float(x.mean()+1.96*se)]}
