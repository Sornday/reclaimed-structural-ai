# ==========================================================
# FILE: scripts/visualizer.py
# PURPOSE: Visualize summary results: PDF status, citations, source types
# AUTHOR: AxSK & Dr. Sunday (Team Build)
# ==========================================================

import os
import pandas as pd
import matplotlib.pyplot as plt

def visualize_summary_data(csv_path: str, output_dir="outputs/summary_charts"):
    os.makedirs(output_dir, exist_ok=True)
    df = pd.read_csv(csv_path)

    # --- Bar: PDF Status ---
    pdf_counts = df["pdf_downloaded"].value_counts()
    plt.figure()
    pdf_counts.index = pdf_counts.index.map(lambda x: "Yes" if x == "✅" else "No")
    pdf_counts.plot(kind="bar", color=["green", "red"])
    plt.title("PDF Download Success vs Fail")
    plt.xlabel("PDF Downloaded")
    plt.ylabel("Number of Papers")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "pdf_status.png"))
    plt.close()

    # --- Histogram: Citations ---
    df["citationCount"] = pd.to_numeric(df["citationCount"], errors="coerce")
    df["citationCount"].dropna().plot.hist(bins=10, color="skyblue", edgecolor="black")
    plt.title("Citation Count Distribution")
    plt.xlabel("Citations")
    plt.ylabel("Number of Papers")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "citation_histogram.png"))
    plt.close()

    # --- Pie: Summary Source ---
    if "source" in df.columns:
        source_counts = df["source"].value_counts()
        plt.figure()
        source_counts.plot.pie(autopct="%1.1f%%", startangle=90, colors=["gold", "lightgrey"])
        plt.title("Summary Source Distribution")
        plt.ylabel("")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "source_pie.png"))
        plt.close()

    print(f"📊 Summary visualizations saved to: {output_dir}")


def run_visualization_dashboard():
    print("\n📂 Launching Visual Summary Viewer...")
    default_path = "exports/csv"
    print(f"📁 Available CSVs in: {default_path}")
    
    try:
        csvs = [f for f in os.listdir(default_path) if f.endswith(".csv")]
        if not csvs:
            print("⚠️ No CSV files found.")
            return

        for idx, file in enumerate(csvs, 1):
            print(f"{idx}. {file}")
        choice = int(input("\nSelect file to visualize [1-N]: "))
        if 1 <= choice <= len(csvs):
            chosen = os.path.join(default_path, csvs[choice - 1])
            visualize_summary_data(chosen)
        else:
            print("❌ Invalid choice.")
    except Exception as e:
        print(f"❌ Error: {e}")
