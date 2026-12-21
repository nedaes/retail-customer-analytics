"""Retail transaction analysis: preprocessing, RFM, markets and cohort retention."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

REQUIRED = {"InvoiceNumber","CustomerId","UnitPrice","Quantity","InvoiceDate","Country"}

def read_input(path):
    return pd.read_excel(path) if path.suffix.lower() in {".xls",".xlsx"} else pd.read_csv(path)

def clean(raw):
    missing = REQUIRED - set(raw)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = raw.dropna(subset=["CustomerId","InvoiceNumber"]).drop_duplicates().copy()
    for col in ["UnitPrice","Quantity"]:
        df[col] = pd.to_numeric(df[col],errors="coerce")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"],errors="coerce")
    df = df.dropna(subset=["Quantity","UnitPrice","InvoiceDate"])
    df = df[df.UnitPrice.gt(0)].copy()
    invoices = df.InvoiceNumber.astype(str).str.strip()
    cancelled = invoices.str.upper().str.startswith("C")
    all_invoices = invoices.nunique()
    cancellation_rate = invoices[cancelled].nunique()/all_invoices if all_invoices else 0
    df = df.loc[~cancelled & df.Quantity.gt(0)].copy()
    df["Revenue"] = df.Quantity * df.UnitPrice
    return df, cancellation_rate

def rfm(df):
    reference = df.InvoiceDate.max().normalize() + pd.Timedelta(days=1)
    table=df.groupby("CustomerId").agg(
        LastPurchase=("InvoiceDate","max"), Frequency=("InvoiceNumber","nunique"), MonetaryValue=("Revenue","sum"))
    table["Recency"]=(reference-table.LastPurchase.dt.normalize()).dt.days
    for col, score in [("Recency","R"),("Frequency","F"),("MonetaryValue","M")]:
        q=table[col].quantile([.25,.5,.75]).tolist()
        table[score]=1+table[col].gt(q[0]).astype(int)+table[col].gt(q[1]).astype(int)+table[col].gt(q[2]).astype(int)
    table["RFM"]=table["R"].astype(str)+table["F"].astype(str)+table["M"].astype(str)
    exact={"144":"Best","344":"AlmostLost","444":"LostBigSpenders","441":"LostCheap"}
    table["Segment"]=[exact.get(s,"Loyal" if s[1]=="4" else "BigSpenders" if s[2]=="4" else "Normal") for s in table.RFM]
    return table.drop(columns="LastPurchase").reset_index()

def retention(df):
    dates=df[["CustomerId","InvoiceDate"]].copy()
    dates["Month"]=dates.InvoiceDate.dt.to_period("M")
    dates["Cohort"]=dates.groupby("CustomerId").Month.transform("min")
    dates["Age"]=(dates.Month.astype("int64")-dates.Cohort.astype("int64"))+1
    matrix=dates.groupby(["Cohort","Age"]).CustomerId.nunique().unstack()
    latest=dates.Month.max()
    for cohort in matrix.index:
        for age in matrix.columns:
            if cohort+int(age)-1 <= latest and pd.isna(matrix.loc[cohort,age]):
                matrix.loc[cohort,age]=0
    return matrix.div(matrix[1],axis=0)*100

def analyze(df,out):
    out.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(12,4))
    df.groupby(df.InvoiceDate.dt.day_name()).InvoiceNumber.nunique().reindex(
        ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]).fillna(0).plot.bar(ax=axes[0],color="#246b9f")
    axes[0].set(title="Orders by weekday",ylabel="Unique orders",xlabel="")
    df.groupby(df.InvoiceDate.dt.to_period("M")).Revenue.sum().plot.bar(ax=axes[1],color="#278b78")
    axes[1].set(title="Monthly sales",ylabel="Revenue (input currency)",xlabel="")
    fig.tight_layout();fig.savefig(out/"sales_patterns.png",dpi=150);plt.close(fig)
    segments=rfm(df)
    segments.Segment.value_counts().rename_axis("Segment").to_csv(out/"segment_counts.csv")
    market=df[df.Country.ne("United Kingdom")].groupby("Country").agg(
        Sales=("Revenue","sum"),Customers=("CustomerId","nunique"))
    if not market.empty:
        fig,ax=plt.subplots(figsize=(7,5));ax.scatter(market.Sales,market.Customers,color="#246b9f")
        for name,row in market.iterrows():
            ax.annotate(str(name),(row.Sales,row.Customers),fontsize=8,xytext=(3,4),textcoords="offset points")
        ax.axvline(market.Sales.quantile(.75),ls="--",color="gray")
        ax.axhline(market.Customers.quantile(.75),ls="--",color="gray")
        ax.set(title="Market comparison (excluding UK)",xlabel="Sales (input currency)",ylabel="Customers")
        fig.tight_layout();fig.savefig(out/"market_study.png",dpi=150);plt.close(fig)
    cohort=retention(df)
    cohort.to_csv(out/"cohort_retention.csv")
    fig,ax=plt.subplots(figsize=(10,5));sns.heatmap(cohort,annot=True,fmt=".0f",vmin=0,vmax=100,cmap="BuGn",ax=ax)
    ax.set(title="Monthly customer retention (%)",xlabel="Months since first purchase (1 = first)",ylabel="First purchase month")
    fig.tight_layout();fig.savefig(out/"retention.png",dpi=150);plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,default=Path("data/demo.csv"));p.add_argument("--output",type=Path,default=Path("outputs"))
    args=p.parse_args();raw=read_input(args.input);df,cancel=clean(raw)
    if df.empty: raise ValueError("No valid transactions")
    print(f"Input rows: {len(raw):,}; valid rows: {len(df):,}; cancellation rate among eligible invoices: {cancel:.2%}")
    analyze(df,args.output)
if __name__=="__main__": main()
