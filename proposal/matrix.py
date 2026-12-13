"""Decision matrix: disclosed weights, 1–10 scores (10 = best for the investor; for Risk, 10 = lowest risk).
'IE' marks criteria where evidence is insufficient; those get a neutral 5 for every project."""
W = {"Developer credibility":15,"Location":10,"Affordability":8,"Payment flexibility":8,"Capital efficiency":8,
     "Appreciation (IE)":8,"Rental income":10,"Liquidity":8,"Long-term potential":10,"Risk (10 = lowest)":10,"Lifestyle":5}
S = {  # Naseem, Wilds, Samana P1, Samana P2
 "Developer credibility":(6,9,6,6),"Location":(6,8,6,6),"Affordability":(5,4,7,9),"Payment flexibility":(3,7,9,6),
 "Capital efficiency":(3,6,9,6),"Appreciation (IE)":(5,5,5,5),"Rental income":(4,5,7,7),"Liquidity":(4,7,5,6),
 "Long-term potential":(6,7,7,7),"Risk (10 = lowest)":(6,8,5,5),"Lifestyle":(9,8,5,5)}
assert sum(W.values()) == 100
tot = [sum(W[k]*S[k][i] for k in W)/100 for i in range(4)]
print(dict(zip(["Naseem","Wilds","Samana1","Samana2"], [round(t,2) for t in tot])))
# sensitivity: income-focused and preservation-focused weightings
for name, adj in {"Income focus":{"Rental income":25,"Lifestyle":0,"Location":5,"Long-term potential":5},
                  "Low-cash focus":{"Capital efficiency":18,"Payment flexibility":18,"Affordability":13,"Lifestyle":0,"Developer credibility":10,"Long-term potential":5,"Location":5},
                  "Lifestyle focus":{"Lifestyle":25,"Rental income":3,"Capital efficiency":3,"Payment flexibility":5,"Affordability":4}}.items():
    w = dict(W, **adj); s = sum(w.values())
    print(name, s, [round(sum(w[k]*S[k][i] for k in w)/s, 2) for i in range(4)])
