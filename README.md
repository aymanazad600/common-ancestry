# How we are all related

**By the fourth generation, everyone in this family can trace a path back to D. F never had a child.** Both had the same chance of becoming a parent. How soon does one founder appear in everyone’s family history?

I wrote a Python simulation for Ivan Booth’s mathematics course at Memorial University of Newfoundland. I wanted to see how long it takes for six people to share one ancestor, and how much longer it takes for them to share the same set of founders.

[**Explore the interactive family tree →**](https://aymanazad600.github.io/common-ancestry/)

[![Paths from D reach everyone in the fourth generation. F has no children.](tree.png)](https://aymanazad600.github.io/common-ancestry/)

## Follow one family

Choose **Opening example** in the menu. For offline use, download `index.html` and open it in a browser. The letters A through F represent the six people who start the tree, called **founders**.

1. Select **F**. No line leaves the circle. When the program chose parents for the next generation, it missed F every time.
2. Select **D**. The red lines reach everyone in row four. Look at the first and fifth people in that row. One traces back to A, D and E. The other traces back to D alone.
3. Choose **6** below the tree. Now everyone traces back to A, B, D and E. From here on, every child inherits that same list.

## What happened across 10,000 families?

I ran the experiment again with 10,000 simulated families. The founders count as generation one. In 103 runs, both milestones happened in the same generation. The menu lets you explore the first 50 families individually.

| What I measured | What I found |
| --- | --- |
| When did everyone first share a founder? | In 9,336 families, this happened in generation three or four. |
| When did everyone’s lists first match? | In 5,480 families, this happened in generation six or seven. |
| How many founders appeared on the final list? | Five was the most common result, in 4,687 families. The opening family had four. |

## What the mathematics tells us

The [mathematical notes](https://aymanazad600.github.io/common-ancestry/#proofs) derive the probabilities, prove that the lists agree eventually with probability one and show how to check each chart. In the fixed-size model the **expected final list size is about 4.9790**. The sample mean was 4.9688.

The original assignment follows founders forward. [Joseph Chang’s 1999 paper](https://doi.org/10.1239/aap/1029955256) looks backward from a present population. The chart labels describe the forward experiment. Its row numbers include the founding row.

<details>
<summary>How the model works</summary>

Each generation has six people. For each child, the program draws two parents independently from the previous six. Each parent has the same chance on each draw. If the same name comes up twice, the tree shows one line.

The program combines each pair of parents’ lists and counts each founder once. The paper uses **MRCA** (most recent common ancestor) for the first generation with a founder on every list. At **ACA** (all common ancestors), all six lists match. These measures track only the original six founders. The program does not search later rows for a more recent ancestor.

Across 10,000 runs, the first shared founder appeared in row 3.6164 on average. The lists first matched in row 6.8594 on average. The final lists averaged 4.9688 founders.

The chance that F specifically has no children is (5/6)¹², or 11.22%. What are the odds that at least one of the six founders has no children? Counting the possible outcomes of twelve draws by inclusion–exclusion gives 56.2184%. A separate simulation found a missing founder in 55,976 of 100,000 trials.

</details>

<details>
<summary>Reproduce the results in Python</summary>

Use Python 3.9 or later. The program uses the standard library. The first command prints the distributions. The second checks the mathematics with exact fractions and verifies the chart counts. The third runs the tests. The optional last command rebuilds the page data with seed 42 to match the written calculations. For other seeds, omit `--build`.

```sh
python ancestry.py --seed 42
python verify_math.py
python -m unittest -v
python ancestry.py --seed 42 --build
```

The main experiment uses seed 42, the probability check uses 43 and the opening example uses 15405.

</details>

<details>
<summary>About the original paper</summary>

Ayman Azad, *How We Are All Related: Simulating the Journey to Common Ancestry*, Mathematics 2030/2130, Project 1, Memorial University of Newfoundland. Prepared for Ivan Booth. The paper is dated February 5, 2025.

This edition follows the paper’s fixed population of six. The handout also asks about population growth. This edition covers the fixed-size case only. The paper and its Python appendix document the run counts but omit the random seed and full parent choices. The table conflicts with its notes. For example, F appears in generation three even though the notes say F had no children. I chose a new tree that matches the milestones in the notes and corrected a broken line in the printed probability formula. The simulation counts come from fresh runs. The proof of the expected list size is new to this edition.

</details>
