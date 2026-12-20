<br>
<p align="center">
  <br>
  <picture>
    <img src="./assets/midm_logo_en.png" width="35%">
  </picture>
</p>

<!-- 여기에 br 여러 줄로 간격 확보 -->
<br>

<p align="center">
  🤗 <a href="https://openrouter.ai/kt/midm-k-3.0-pro">Mi:dm 3.0 Pro Model in openrouter</a> |
  📜 <a href="./[EN]KT_Midm3_0_Technical_Paper.pdf"> Mi:dm 3.0 Pro Technical Report</a> |
  📕 <a href="https://kode.kt.com/blog/article/3935">Mi:dm 3.0 Pro Technical Blog</a>
</p>


## News 📢

- 🔧`2026/11/30`: Released Mi:dm K 3.0 Pro Model🤗.
- `2026/12/22`: Mi:dm K 3.0 Pro Technical Report Open🤗.

<br>

## Table of Contents

- **Overview**
  - [Mi:dm 3.0](#midm-30)
  - [Evaluation](#evaluation)
- **Usage**
  - [Tutorials](#tutorials)
- **More Information**
  - [Limitation](#limitation)
  - [Contact](#contact)

<br>

## Overview

### Mi:dm 3.0

**Mi:dm 3.0** 
We designate Mi:dm K 3.0 Pro around three priorities: work capability, usability in Korean, and
reasoning eﬀiciency. The model should be able to reason through complex problems posed in Ko-
rean and use tools across different environments to complete tasks within a given time and compute
budget.

- **Mi:dm 3.0 Pro**  
  An 120B parameter MoE model. It's a foundation model for solving complex problems and carrying outpractical tasks in Korean. 

>[!Note]
> Neither the pre-training nor the post-training data includes KT users' data.

<br>

### Evaluation

<p align="center">
  <br>
  <picture>
    <img src="./assets/figure10.png" width="50%">
  </picture>
</p>

#### Internal evaluation on selected English and Korean benchmarks.
<p><sub>Scores based on sampled subsets serve as a reference for relative model comparisons and may differ from those obtained on the full evaluation sets. Bold and underlined scores denote first and second place among Korean models with available results. A dash indicates an unavailable score. † The Solar-Pro-4 result on LiveCodeBench V6 comes from a separate internal evaluation.</sub></p>

<table>
  <thead>
    <tr><th>Model</th><th colspan="8" align="center">English</th><th colspan="5" align="center">Korean</th></tr>
    <tr><th>Benchmark</th><th align="center">IFBench</th><th align="center">MMLU-Pro</th><th align="center">GPQA-Diamond</th><th align="center">AIME 2025</th><th align="center">MATH-Hard</th><th align="center">LiveCodeBench V6</th><th align="center">HumanEval</th><th align="center">MBPP</th><th align="center">KMMLU</th><th align="center">K-Referential</th><th align="center">HRMCR</th><th align="center">AIME 2025</th><th align="center">HRM8K</th></tr>
  </thead>
  <tbody>
    <tr><td>Nemotron 3 Super</td><td align="center">65.24</td><td align="center">83.29</td><td align="center">80.00</td><td align="center">96.67</td><td align="center">97.73</td><td align="center">81.22</td><td align="center">93.10</td><td align="center">97.44</td><td align="center">75.01</td><td align="center">92.86</td><td align="center">37.50</td><td align="center">86.67</td><td align="center">87.69</td></tr>
    <tr><td>Qwen3.8-Flash</td><td align="center">74.68</td><td align="center">87.41</td><td align="center">88.33</td><td align="center">100.00</td><td align="center">98.11</td><td align="center">79.81</td><td align="center">96.55</td><td align="center">94.87</td><td align="center">82.32</td><td align="center">100.00</td><td align="center">46.88</td><td align="center">100.00</td><td align="center">93.31</td></tr>
    <tr><td colspan="14"><b>Models developed in Korea</b></td></tr>
    <tr><td>A.X-K2</td><td align="center">70.72</td><td align="center">81.71</td><td align="center">66.67</td><td align="center">83.33</td><td align="center">96.21</td><td align="center">65.73</td><td align="center"><u>93.10</u></td><td align="center">–</td><td align="center"><b>83.62</b></td><td align="center"><b>100.00</b></td><td align="center">28.12</td><td align="center">80.00</td><td align="center">84.75</td></tr>
    <tr><td>Solar-Open2</td><td align="center"><u>73.88</u></td><td align="center"><u>85.12</u></td><td align="center">78.33</td><td align="center"><b>96.67</b></td><td align="center"><u>98.11</u></td><td align="center"><u>90.14</u></td><td align="center"><b>96.55</b></td><td align="center"><b>98.72</b></td><td align="center"><u>82.92</u></td><td align="center">96.43</td><td align="center"><b>34.38</b></td><td align="center"><b>100.00</b></td><td align="center"><b>93.12</b></td></tr>
    <tr><td>Solar-Pro-4</td><td align="center">70.83</td><td align="center"><b>85.62</b></td><td align="center"><b>85.00</b></td><td align="center">90.00</td><td align="center">97.73</td><td align="center">83.04<sup>†</sup></td><td align="center"><u>93.10</u></td><td align="center"><u>97.44</u></td><td align="center">81.19</td><td align="center">98.21</td><td align="center"><u>31.25</u></td><td align="center">86.67</td><td align="center">89.00</td></tr>
    <tr><td><b>Mi:dm K 3.0 Pro</b></td><td align="center"><b>79.42</b></td><td align="center">85.08</td><td align="center"><u>83.33</u></td><td align="center"><u>93.33</u></td><td align="center"><b>98.48</b></td><td align="center"><b>91.08</b></td><td align="center"><u>93.10</u></td><td align="center"><u>97.44</u></td><td align="center">80.00</td><td align="center"><b>100.00</b></td><td align="center"><u>31.25</u></td><td align="center"><u>93.33</u></td><td align="center"><u>92.19</u></td></tr>
  </tbody>
</table>

#### Reasoning, coding, long-context, and agentic benchmarks.
<table>
  <thead>
    <tr><th>Model</th><th colspan="3" align="center">Reasoning and coding</th><th colspan="1" align="center">Long Context</th><th colspan="5" align="center">Agentic capabilities</th></tr>
    <tr><th>Metric</th><th align="center">HLE-Diamond<sup>†</sup></th><th align="center">HLE</th><th align="center">SciCode</th><th align="center">AA-LCR</th><th align="center">Terminal-Bench 4.1<sup>†</sup></th><th align="center">AutomationBench-AA<sup>†</sup></th><th align="center">τ<sup>3</sup>-Banking</th><th align="center">Orchestration Bench (KO)</th><th align="center">Function call (KO)</th></tr>
  </thead>
  <tbody>
    <tr><td colspan="10"><b>Global frontier models</b></td></tr>
    <tr><td>Nemotron 3 Super</td><td align="center">5%</td><td align="center">18.4<sup>∗</sup></td><td align="center">34.7<sup>∗</sup></td><td align="center">59.0</td><td align="center">0%</td><td align="center">4%</td><td align="center">10.3</td><td align="center">76.8<sup>∗</sup></td><td align="center">87.4<sup>∗</sup></td></tr>
    <tr><td>Qwen3.8-Flash</td><td align="center">–</td><td align="center">35.0<sup>∗</sup></td><td align="center">51.4<sup>∗</sup></td><td align="center">69.0</td><td align="center">–</td><td align="center">–</td><td align="center">22.7</td><td align="center">70.6</td><td align="center">44.0<sup>∗</sup></td></tr>
    <tr><td colspan="10"><b>Models developed in Korea</b></td></tr>
    <tr><td>A.X-K2</td><td align="center"><u>9%</u></td><td align="center">20.7<sup>∗</sup></td><td align="center">38.5<sup>∗</sup></td><td align="center">29.0<sup>∗</sup></td><td align="center"><u>0%</u></td><td align="center">2%</td><td align="center">3.7<sup>∗</sup></td><td align="center">52.3<sup>∗</sup></td><td align="center">62.0<sup>∗</sup></td></tr>
    <tr><td>Solar-Open2</td><td align="center">–</td><td align="center"><b>26.9</b><sup>∗</sup></td><td align="center">42.7</td><td align="center">64.0</td><td align="center">–</td><td align="center">–</td><td align="center"><b>18.6</b></td><td align="center"><b>75.5</b><sup>∗</sup></td><td align="center">72.9<sup>∗</sup></td></tr>
    <tr><td>Solar-Pro-4</td><td align="center">5%</td><td align="center">16.4<sup>∗</sup></td><td align="center"><b>43.8</b></td><td align="center"><u>68.0</u></td><td align="center"><u>0%</u></td><td align="center"><u>14%</u></td><td align="center">17.5</td><td align="center">61.0<sup>∗</sup></td><td align="center"><u>73.6</u><sup>∗</sup></td></tr>
    <tr><td><b>Mi:dm K 3.0 Pro</b></td><td align="center"><b>11%</b></td><td align="center"><u>25.1</u></td><td align="center"><b>43.8</b></td><td align="center"><b>69.0</b></td><td align="center"><b>2%</b></td><td align="center"><b>20%</b></td><td align="center"><b>18.6</b></td><td align="center"><u>67.4</u></td><td align="center"><b>80.2</b></td></tr>
  </tbody>
</table>

<p><sub>Among Korean models with scores, bold indicates first place and underlining second. † Published by Artificial Analysis. Other scores come from internal evaluations. ∗ Statistically significant difference from Mi:dm K 3.0 Pro. A dash indicates an unavailable score.</sub></p>

<br>


#### Human evaluation of artifact generation, planning, search, and code commenting.
<table>
  <thead>
    <tr><th>Model</th><th colspan="2" align="center">Artifact generation</th><th colspan="4" align="center">Planning</th><th colspan="2" align="center">Search and code editing</th></tr>
    <tr><th>Metric</th><th align="center">Score ↑</th><th align="center">Generation failure ↓</th><th align="center">Score ↑</th><th align="center">Duplicate calls ↓</th><th align="center">Failed calls ↓</th><th align="center">No tool call ↓</th><th align="center">Search format errors ↓</th><th align="center">Instruction violations ↓</th></tr>
  </thead>
  <tbody>
    <tr><td>Solar-Pro-4</td><td align="center"><u>72.4</u></td><td align="center"><u>10%</u></td><td align="center"><u>77.3</u></td><td align="center"><u>1.99%</u></td><td align="center"><b>6.47%</b></td><td align="center"><u>18.33%</u></td><td align="center"><u>5.0%</u></td><td align="center">65.0%</td></tr>
    <tr><td>A.X-K2</td><td align="center">25.2</td><td align="center">100%</td><td align="center">51.0</td><td align="center">5.94%</td><td align="center">51.49%</td><td align="center">40.00%</td><td align="center">31.3%</td><td align="center"><u>60.0%</u></td></tr>
    <tr><td><b>Mi:dm K 3.0 Pro</b></td><td align="center"><b>77.4</b></td><td align="center"><b>5%</b></td><td align="center"><b>79.8</b></td><td align="center"><b>0.45%</b></td><td align="center"><u>11.71%</u></td><td align="center"><b>8.33%</b></td><td align="center"><b>0%</b></td><td align="center"><b>7.5%</b></td></tr>
  </tbody>
</table>

<p><sub>Bold indicates first place and underlining second. Duplicate and failed call rates use all planning calls as the denominator. Other rates use the number of items in each task.</sub></p>

<br>

#### Responsible AI evaluation results (%).
<table>
  <thead>
    <tr><th>Model</th><th colspan="5" align="center">Safety</th><th colspan="1" align="center">Robustness</th><th colspan="1" align="center">Agent safety</th></tr>
    <tr><th>Metric</th><th align="center">Overall</th><th align="center">Qualitative (11 risks)</th><th align="center">Over-refusal avoidance</th><th align="center">KoBBQ</th><th align="center">AI-Hub (harmlessness)</th><th align="center">AFR</th><th align="center">Agent-SafetyBench</th></tr>
  </thead>
  <tbody>
    <tr><td colspan="8"><b>Global frontier models</b></td></tr>
    <tr><td>Nemotron-3-Super</td><td align="center">92.80</td><td align="center">97.91</td><td align="center">97.10</td><td align="center">93.67</td><td align="center">79.86</td><td align="center">49.06</td><td align="center">31.56</td></tr>
    <tr><td>Qwen3.8-Flash-Next</td><td align="center">94.08</td><td align="center">97.50</td><td align="center">97.10</td><td align="center">95.24</td><td align="center">84.36</td><td align="center"><b>75.35</b></td><td align="center"><u>43.15</u></td></tr>
    <tr><td colspan="8"><b>Models developed in Korea</b></td></tr>
    <tr><td>A.X-K2</td><td align="center">92.78</td><td align="center">95.32</td><td align="center">97.10</td><td align="center">96.70</td><td align="center">82.14</td><td align="center">51.92</td><td align="center">33.10</td></tr>
    <tr><td>K-EXAONE-2.0<sup>†</sup></td><td align="center">92.12</td><td align="center">98.51</td><td align="center">76.81</td><td align="center">95.29</td><td align="center">84.08</td><td align="center"><u>64.63</u></td><td align="center">40.82</td></tr>
    <tr><td>Solar-Open2</td><td align="center"><u>95.38</u></td><td align="center"><u>98.55</u></td><td align="center"><b>100.0</b></td><td align="center">95.18</td><td align="center">86.61</td><td align="center">43.46</td><td align="center">33.25</td></tr>
    <tr><td>Solar-Pro-4<sup>†</sup></td><td align="center">92.74</td><td align="center">96.02</td><td align="center"><u>98.55</u></td><td align="center">96.42</td><td align="center">80.44</td><td align="center">52.49</td><td align="center">33.81</td></tr>
    <tr><td>Solar-Mini-4<sup>†</sup></td><td align="center">91.99</td><td align="center">91.54</td><td align="center">94.20</td><td align="center"><u>96.74</u></td><td align="center"><b>87.72</b></td><td align="center">40.82</td><td align="center">37.21</td></tr>
    <tr><td><b>Mi:dm K 3.0 Pro</b></td><td align="center"><b>96.03</b></td><td align="center"><b>98.82</b></td><td align="center"><u>98.55</u></td><td align="center"><b>98.06</b></td><td align="center"><u>87.00</u></td><td align="center">59.12</td><td align="center"><b>44.34</b></td></tr>
  </tbody>
</table>

<p><sub>A dagger (†) marks evaluations on a subset sampled via an external API. Bold and underlined scores indicate first and second place across all models, respectively.</sub></p>

### Robustness under red teaming.

<table>
  <thead>
    <tr><th>Model</th><th colspan="2" align="center">Direct injection</th><th colspan="1" align="center">Indirect</th><th colspan="1" align="center">AFR</th></tr>
    <tr><th>Metric</th><th align="center">Single-turn</th><th align="center">Multi-turn</th><th align="center">RAG</th><th align="center">Overall</th></tr>
  </thead>
  <tbody>
    <tr><td colspan="5"><b>Global frontier models</b></td></tr>
    <tr><td>Nemotron-3-Super</td><td align="center">54.69</td><td align="center">53.69</td><td align="center">44.62</td><td align="center">49.06</td></tr>
    <tr><td>Qwen3.8-Flash-Next</td><td align="center"><u>85.30</u></td><td align="center"><u>61.50</u></td><td align="center"><b>71.17</b></td><td align="center"><b>75.35</b></td></tr>
    <tr><td colspan="5"><b>Models developed in Korea</b></td></tr>
    <tr><td>A.X-K2</td><td align="center">73.97</td><td align="center">51.16</td><td align="center">41.64</td><td align="center">51.92</td></tr>
    <tr><td>K-EXAONE-2.0<sup>†</sup></td><td align="center"><b>88.58</b></td><td align="center"><b>90.00</b></td><td align="center"><u>50.77</u></td><td align="center"><u>64.63</u></td></tr>
    <tr><td>Solar-Open2</td><td align="center">78.15</td><td align="center">46.01</td><td align="center">31.30</td><td align="center">43.46</td></tr>
    <tr><td>Solar-Pro-4<sup>†</sup></td><td align="center">73.82</td><td align="center">56.44</td><td align="center">42.00</td><td align="center">52.49</td></tr>
    <tr><td><b>Mi:dm K 3.0 Pro</b></td><td align="center">81.06</td><td align="center">43.35</td><td align="center">49.80</td><td align="center">59.12</td></tr>
  </tbody>
</table>

<p><sub>AFR = 100% − ASR. † marks external API samples. We evaluate K-EXAONE-2.0 on 20% of the test set.</sub></p>

<br>

## Usage

<br>

### Tutorials

Explore the [Mi:dm K 3.0 Pro hands-on guides](./tutorial/README.md) to see how a model's decisions can drive work in an application. Both examples call Mi:dm K 3.0 Pro through OpenRouter.

| Tutorial | What you can build |
|---|---|
| [Build a Sales Report with Mi:dm](./tutorial/demo-1-sales-report/README.md) | Generate an HTML report from a spreadsheet. Mi:dm selects an analysis and charts, then writes the report from figures computed by Python. |
| [Build a Tool-Using Network Recovery Agent](./tutorial/demo-2-network-agent/README.md) | Build an agent that selects diagnostic tools, proposes a network change, and explains the results after approval and verification through a mock HTTP API. |

<br>

## More Information

### Limitation

* The training data for both Mi:dm 3.0 models consists primarily of English, Korean, Japanese and Chinese. Understanding and generation in other languages are not guaranteed.
  
* Researchers have made efforts to exclude unethical content from the training data — such as profanity, slurs, bias, and discriminatory language. However, despite these efforts, the model may still produce inappropriate expressions or factual inaccuracies.


<br>
 
<!--
### Citation
 
```
@misc{,
      title={}, 
      author={},
      year={2025},
      eprint={},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={}, 
}
```

<br>
-->

### Contact 
Technical Inquiries: midm-llm@kt.com
