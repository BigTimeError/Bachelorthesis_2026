import pandas as pd
import matplotlib.pyplot as plt

#add_result_csv(["model", "algorithm", "obfuscation", "prompt", "prediction", "correct"])

csv_file = "evaluation_results/results_cleaned.csv"

# Accuracy pro model pro algorithm
# Accuracy pro model pro technique
# accuracy pro model pro prompt
# accuracy pro model pro prompt pro algo pro technik
# Find what algorithms are confusesd with the most when incorrect answer
# No heatmap creation, as it would not have the wanted effect ona  one-shot study

def accuracy(df, group_cols, filter_model=None, print_result=True):
    d = df.copy()

    if filter_model is not None:
        d = d[d["model"] == filter_model]

    result = (
        d.groupby(group_cols)["correct"]
        .mean()
        .mul(100)
        .reset_index(name="accuracy")
    )

    if print_result:
        print("\n" + "="*60)
        print(f"Accuracy grouped by: {group_cols}")
        print("="*60)

        if len(group_cols) == 1:
            print(result.set_index(group_cols[0]))
        else:
            if group_cols[0] < group_cols[1]:
                print(
                    result.pivot_table(
                        index=group_cols[0],
                        columns=group_cols[1],
                        values="accuracy"
                    ).round(2)
                )
            else:
                print(
                    result.pivot_table(
                        index=group_cols[1],
                        columns=group_cols[0],
                        values="accuracy"
                    ).round(2)
                )

    return result


def full_calculation_accuracy(df):
    d = df.copy()
    accuracy_df = (
        d.groupby(
            ["model", "prompt", "algorithm", "obfuscation"]
        )["correct"]
        .mean()
        .reset_index()
        .rename(columns={"correct": "accuracy"})
    )

    accuracy_df["accuracy"] *= 100

    for model in accuracy_df["model"].unique():
        print(f"\n{'='*60}")
        print(model)
        print(f"{'='*60}")

        model_df = accuracy_df[accuracy_df["model"] == model]

        for prompt in model_df["prompt"].unique():
            print(f"\n{prompt}")
            prompt_df = model_df[model_df["prompt"] == prompt]

            pivot = prompt_df.pivot(
                index="algorithm",
                columns="obfuscation",
                values="accuracy"
            )

            print(pivot.round(2).fillna("-"))

    return accuracy_df

def plot_grouped_accuracy(acc_df, category_col, title=None, save=False):

    pivot = acc_df.pivot(
        index=category_col,
        columns="model",
        values="accuracy"
    )

    ax = pivot.plot(
        kind="bar",
        figsize=(10, 6),
        width=0.8
    )

    ax.set_ylim(0, 100)
    ax.set_ylabel("Accuracy (%)")
    ax.set_xlabel(category_col.capitalize())

    if title is None:
        title = f"Accuracy by {category_col}"

    ax.set_title(title)
    ax.legend(title="Model")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    if save:
        filename = f"evaluation_results\diagrams\{category_col}_accuracy.png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")

    plt.show()



def find_confusions(df, threshold=0.33, strongConfusions = False):
    df_errors = df[df["correct"] == 0]

    confusion = pd.crosstab(
        df_errors["algorithm"],
        df_errors["prediction"]
    )

    print("\n" + "="*60)
    if strongConfusions:
        print("STRONG CONFUSIONS")
        print(f"Threshold: {threshold:.0%}")
    else:  
        print("CONFUSIONS")
    print("="*60)

    for true_algo in confusion.index:
        row = confusion.loc[true_algo]
        total_errors = row.sum()

        if total_errors == 0:
            continue

        errors = row.drop(true_algo, errors="ignore")

        if total_errors == 0:
            continue

        print(f"\n======= True algorithm: {true_algo}")
        print(f"======= Total errors: {int(total_errors)}")

        found_any = False

        for pred_algo, count in errors.items():
            if count == 0:
                continue
            
            share = count / total_errors

            if strongConfusions:
                if share >= threshold:
                    found_any = True

                    print(f"   Confused with: {pred_algo}")
                    print(f"    =>{share:.1%} of all incorrect predictions")
            else:
                found_any = True

                print(f"   Confused with: {pred_algo}")
                print(f"      {share:.1%} of all incorrect predictions")

        if not found_any:
            print("No strong confusion detected")


def main():
    df = pd.read_csv(csv_file)
    df["correct"] = df["correct"].astype(int)

    print("\nLOADED DATA")
    print(df.head())

    # Overall accuracies (across all models)
    acc_overall = accuracy(df, ["model"])
    accuracy(df, ["algorithm"])
    accuracy(df, ["obfuscation"])
    accuracy(df, ["prompt"])

    # Accuracy algorithm per obfuscation technique (across all models)
    accuracy(df, ["algorithm", "obfuscation"])
    # Accuracy prompt per obfuscation technique (across all models)
    accuracy(df, ["prompt", "obfuscation"])

    # Accuracies per model
    acc_algorithm = accuracy(df, ["model", "algorithm"])
    ac_obfuscation = accuracy(df, ["model", "obfuscation"])
    acc_prompt = accuracy(df, ["model", "prompt"])

    #plot_grouped_accuracy(acc_overall, "model", save=True)
    plot_grouped_accuracy(acc_algorithm, "algorithm", save=True)
    plot_grouped_accuracy(ac_obfuscation, "obfuscation", save=True)
    plot_grouped_accuracy(acc_prompt, "prompt", save=True)

    # Full accuracies (per model per prompt per algorithm per technique)
    acc_df = full_calculation_accuracy(df)

    find_confusions(df)
    find_confusions(df, strongConfusions=True)



if __name__ == "__main__":
    main()





