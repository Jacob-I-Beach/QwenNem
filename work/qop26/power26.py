"""Design examples for a two-sided exact paired test at alpha .05.
Sum over the binomial number of Discordant pairs and the conditional direction of those differences.
These examples assume independent project families with homogeneous win/loss probabilities."""
from base26 import *
import numpy as np
from scipy.stats import binom
def power(n,d,g):
    assert 0<g<=d<1
    ix=np.arange(n+1)
    # largest rejectable count in lower tail. ppf is first k with CDF >= 0.025
    tail=binom.ppf(.025,ix,.5).astype(int)-1
    p=(d+g)/(2*d)
    conditional=binom.cdf(tail,ix,p)+binom.sf(ix-tail-1,ix,p)
    result=float(np.sum(binom.pmf(ix,n,d)*conditional))
    assert 0<=result<=1.000001
    if n<=64:
        exact=0
        for j in range(n+1):
            pr=math.comb(n,j)*d**j*(1-d)**(n-j)
            for k in range(j+1):
                if 40*sum(math.comb(j,a)for a in range(min(k,j-k)+1))<=2**j:
                    exact+=pr*math.comb(j,k)*p**k*(1-p)**(j-k)
        assert abs(exact-result)<1e-10
    return result
def calculate():
    table=[dict(n=n,discordance=d,effect=g,power=power(n,d,g))for d in [.15,.25,.4]for g in [.05,.10]for n in [64,128,256,512,1024,1536,2048]]
    save(OUT/'power.json',dict(method='Two-sided exact paired binomial with 5% significance. D is the probability of different binary grades. Conditional probability R2 wins is (D + effect) / (2D). Average exact rejection probability across Binomial(N,D) discordance counts. Independent, identically distributed project pairs only. Repeated variants and correlated templates do not satisfy this assumption. Hypothetical alternatives. Not estimates of the true effect.',table=table))
    print([(x['n'],x['effect'],round(x['power'],3))for x in table if x['discordance']==.25])
if __name__=='__main__':calculate()
