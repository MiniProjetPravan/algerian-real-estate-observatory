"""Three active, source-compatible market hypotheses."""
from scipy.stats import kruskal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from acquisition.common import ROOT
from analysis.descriptive_statistics import retrieve,populations
from analysis.run_analysis import write
from analysis.hypotheses import run as historical_tests


def calculate(cohorts):
    frame=cohorts['sale_total'][0]
    sales=frame[frame.price_dzd.gt(0)].copy()
    tests=[]
    for key,dimension,label in [("H1","wilaya_name","wilaya"),("H3","type_code","type de bien")]:
        groups=[(str(name),g.price_dzd.to_numpy()) for name,g in sales.groupby(dimension) if len(g)>=10]
        values=[v for _,v in groups]; n=sum(map(len,values)); stat,p=kruskal(*values)
        tests.append({"id":key,"population":"sale_total","question":f"Les prix de vente diffèrent-ils selon le {label} ?" if key=="H3" else "Les prix de vente diffèrent-ils selon la wilaya ?",
          "h0":"Distributions des prix identiques dans les groupes.","h1":"Au moins une distribution diffère.","method":"Kruskal–Wallis (groupes n ≥ 10)","n":n,"statistic":float(stat),"effect":float(max(0,(stat-len(groups)+1)/(n-len(groups)))),"p_value":float(p),"status":"testé",
          "groups":{k:len(v) for k,v in groups},"interpretation":f"Des différences de distribution selon {label} sont observées. La taille et la composition des biens peuvent expliquer une partie des écarts.","figure":f"hypothesis_{key}.png"})
    # Reuse the historical terrain-rate test and preserve its original family adjustment.
    land=next(test for test in historical_tests(cohorts) if test["id"]=="H1-alt")
    land.update(id="H2", historical_id="H1-alt", historical_p_holm=land["p_holm"],
                question="La superficie des terrains est-elle associée à leur prix au m² ?",
                interpretation="Le lien observé est négatif, mais les données ne suffisent pas à établir une association. L’hypothèse de recherche reste non confirmée.",
                figure="hypothesis_H2.png")
    tests.append(land)
    prev=0
    for i,r in enumerate(sorted(tests,key=lambda r:r["p_value"])):
        prev=max(prev,min(1,(3-i)*r["p_value"]));r.update(p_holm=prev,decision="H0 rejetée" if prev<=.05 else "H0 non rejetée")
    return sorted(tests,key=lambda r:r["id"])


def main():
    cohorts=populations(retrieve())
    sales=cohorts["sale_total"][0]
    tests=calculate(cohorts)
    write(ROOT/"results/active_hypotheses.json",{"alpha":.05,"correction":"Holm","tests":tests,"scope":"Ventes confirmées : prix total DZD (H1/H3), tarif affiché au m² des terrains (H2)."})
    for test in tests:
        fig,ax=plt.subplots(figsize=(9,5))
        if test["id"]=="H2":
            d=cohorts["sale_land_rate"][0][["surface_m2","price_dzd"]].dropna()
            ax.scatter(d.surface_m2,d.price_dzd/1e7,s=8,alpha=.22,color="#14877e");ax.set(xscale="log",yscale="log",xlabel="Superficie (m²)",ylabel="Prix au m² (milliards de centimes)")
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
