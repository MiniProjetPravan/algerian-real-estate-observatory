"""Three active, source-compatible market hypotheses."""
from scipy.stats import kruskal,spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from acquisition.common import ROOT
from analysis.descriptive_statistics import retrieve,populations
from analysis.run_analysis import write


def calculate(frame):
    sales=frame[frame.price_dzd.gt(0)].copy()
    tests=[]
    for key,dimension,label in [("H1","wilaya_name","wilaya"),("H3","type_code","type de bien")]:
        groups=[(str(name),g.price_dzd.to_numpy()) for name,g in sales.groupby(dimension) if len(g)>=10]
        values=[v for _,v in groups]; n=sum(map(len,values)); stat,p=kruskal(*values)
        tests.append({"id":key,"population":"sale_total","question":f"Les prix de vente diffèrent-ils selon le {label} ?" if key=="H3" else "Les prix de vente diffèrent-ils selon la wilaya ?",
          "h0":"Distributions des prix identiques dans les groupes.","h1":"Au moins une distribution diffère.","method":"Kruskal–Wallis (groupes n ≥ 10)","n":n,"statistic":float(stat),"effect":float(max(0,(stat-len(groups)+1)/(n-len(groups)))),"p_value":float(p),"status":"testé",
          "groups":{k:len(v) for k,v in groups},"interpretation":f"Des différences de distribution selon {label} sont observées. La taille et la composition des biens peuvent expliquer une partie des écarts.","figure":f"hypothesis_{key}.png"})
    pairs=sales[["surface_m2","price_dzd"]].dropna(); pairs=pairs[pairs.surface_m2.gt(0)]
    rho,p=spearmanr(pairs.surface_m2,pairs.price_dzd)
    tests.append({"id":"H2","population":"sale_total","question":"La superficie est-elle associée au prix de vente ?","h0":"Absence d'association monotone (rho = 0).","h1":"Association monotone non nulle.","method":"Spearman bilatéral asymptotique","n":len(pairs),"rho":float(rho),"p_value":float(p),"status":"testé","interpretation":"Les biens plus grands affichent généralement des montants plus élevés. Cette association ne démontre pas de causalité.","figure":"hypothesis_H2.png"})
    prev=0
    for i,r in enumerate(sorted(tests,key=lambda r:r["p_value"])):
        prev=max(prev,min(1,(3-i)*r["p_value"]));r.update(p_holm=prev,decision="H0 rejetée" if prev<=.05 else "H0 non rejetée")
    return sorted(tests,key=lambda r:r["id"])


def main():
    sales=populations(retrieve())["sale_total"][0]
    tests=calculate(sales)
    write(ROOT/"results/active_hypotheses.json",{"alpha":.05,"correction":"Holm","tests":tests,"scope":"Ventes, prix total DZD; aucune location ni transaction inconnue."})
    for test in tests:
        fig,ax=plt.subplots(figsize=(9,5))
        if test["id"]=="H2":
            d=sales[["surface_m2","price_dzd"]].dropna()
            d=d[d.surface_m2.gt(0) & d.price_dzd.gt(0)]
            ax.scatter(d.surface_m2,d.price_dzd/1e7,s=8,alpha=.22,color="#14877e");ax.set(xscale="log",yscale="log",xlabel="Superficie (m²)",ylabel="Prix (milliards de centimes)")
        else:
            dim="wilaya_name" if test["id"]=="H1" else "type_code"
            med=sales[sales[dim].isin(test["groups"]) & sales.price_dzd.gt(0)].groupby(dim).price_dzd.median().sort_values()/1e7
            if dim=="type_code":
                med=med.rename(index={"apartment":"Appartement","commercial":"Local commercial","duplex":"Duplex","land":"Terrain","studio":"Studio","villa":"Villa"})
            med.plot.barh(ax=ax,color="#14877e");ax.set_xlabel("Prix médian (milliards de centimes)")
        ax.set_title(test["question"]);fig.tight_layout();fig.savefig(ROOT/"results/figures"/test["figure"],dpi=110);plt.close(fig)
    print([(t["id"],t["n"],t.get("effect",t.get("rho")),t["p_holm"]) for t in tests])

if __name__=="__main__":
    main()
