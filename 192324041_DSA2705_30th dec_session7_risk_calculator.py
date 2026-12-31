"""NexaPay risk calculator. Run: python3 risk_calculator.py
EF is entered in percent (0-100); ARO is incidents per year."""

def evaluate(name, value, ef, aro, cost, ef2, aro2):
    if value < 0 or aro < 0 or aro2 < 0 or cost < 0:
        raise ValueError("value, ARO and cost must not be negative")
    if not (0 <= ef <= 100 and 0 <= ef2 <= 100):
        raise ValueError("EF must be a percentage from 0 to 100")
    sle = value * ef / 100
    ale = sle * aro
    ale2 = value * ef2 / 100 * aro2
    saving = ale - ale2
    net = saving - cost
    rosi = None if cost == 0 else round(net / cost * 100, 2)
    return dict(name=name, sle=sle, ale=ale, ale2=ale2,
                saving=saving, net=net, rosi=rosi)

def rank(rows, key):
    """Equal values share a rank (1, 1, 3). None is not ranked."""
    vals = [round(r[key], 2) for r in rows if r[key] is not None]
    return [None if r[key] is None else
            1 + sum(v > round(r[key], 2) for v in vals) for r in rows]

def report(title, cases):
    rows = [evaluate(*c) for c in cases]
    print("\n" + title)
    for r, a, b in zip(rows, rank(rows, "rosi"), rank(rows, "net")):
        rosi = "n/a" if r["rosi"] is None else f'{r["rosi"]:.2f}%'
        print(f'{r["name"]:<10} SLE={r["sle"]:>10,.0f} ALE={r["ale"]:>9,.0f} '
              f'new={r["ale2"]:>8,.0f} save={r["saving"]:>9,.0f} '
              f'net={r["net"]:>9,.0f} ROSI={rosi:>9} rank_rosi={a} rank_net={b}')
    return rows

BASE = [("DB",      2000000, 40, 0.25, 60000, 20, 0.05),
        ("Gateway",  500000, 100, 0.1, 30000, 100, 0.02),
        ("Laptops",  150000, 50, 2,    25000, 50, 0.5)]

def chart(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x = range(len(rows))
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=160)
    for off, key, label, colour in ((-0.2, "ale", "Before control", "#9aa0a6"),
                                    (0.2, "ale2", "After control", "#1a73e8")):
        bars = ax.bar([i + off for i in x], [r[key] for r in rows], 0.4,
                      label=label, color=colour)
        ax.bar_label(bars, labels=[f'${r[key]:,.0f}' for r in rows], fontsize=9)
    ax.set_xticks(list(x), ["Customer DB", "Payment gateway", "Laptops / credentials"])
    ax.set_ylabel("Annual loss expectancy (USD)")
    ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:,.0f}k")
    ax.set_title("ALE before and after control")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("ale_chart.png")

if __name__ == "__main__":
    base = report("TC1 baseline", BASE)
    report("TC2 ARO = 0", [("NoThreat", 500000, 100, 0, 30000, 100, 0)])
    report("TC3 EF = 100%", [("FullLoss", 500000, 100, 0.1, 30000, 100, 0.02)])
    report("TC4 cost above saving", [("GW0.05", 500000, 100, 0.05, 30000, 100, 0.01)])
    report("TC5 tied ROSI", [("A", 100000, 100, 1, 10000, 100, 0.8),
                             ("B", 200000, 100, 1, 20000, 100, 0.8)])
    report("TC6 zero cost", [("Free", 100000, 50, 1, 0, 50, 0.5)])
    for bad in (("NegARO", 100000, 50, -1, 1000, 50, 0),
                ("EF>100", 100000, 140, 1, 1000, 50, 0)):
        try:
            evaluate(*bad)
            print("TC7 FAIL", bad[0])
        except ValueError as e:
            print("TC7 rejected", bad[0], "-", e)
    report("Task 11 gateway ARO 0.2", [("Gateway", 500000, 100, 0.2, 30000, 100, 0.02)])
    report("DB sensitivity (ARO halved, base, +50%)",
           [(f"ARO {a}", 2000000, 40, a, 60000, 20, a * 0.2) for a in (0.125, 0.25, 0.375)])
    total = {k: sum(r[k] for r in base) for k in ("ale", "ale2", "saving", "net")}
    print("\nTotals", total, "ROSI", round(total["net"] / 115000 * 100, 2))
    chart(base)
