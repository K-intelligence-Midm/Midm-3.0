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

#### Korean

<!-- first half table-->
<table>
<tr>
  <th rowspan="2">Model</th>
  <th colspan="5" align="center">Society & Culture</th>
  <th colspan="3" align="center">General Knowledge</th>
  <th colspan="3" align="center">Instruction Following</th>
</tr>
<tr>
  <th align="center">K-Refer<sup>*</sup></th>
  <th align="center">K-Refer-Hard<sup>*</sup></th>
  <th align="center">Ko-Sovereign<sup>*</sup></th>
  <th align="center">HAERAE</th>
  <th align="center">Avg.</th>
  <th align="center">KMMLU</th>
  <th align="center">Ko-Sovereign<sup>*</sup></th>
  <th align="center">Avg.</th>
  <th align="center">Ko-IFEval</th>
  <th align="center">Ko-MTBench</th>
  <th align="center">Avg.</th>
</tr>

<!-- Small Models -->
<tr>
  <td><strong>Qwen3-4B</strong></td>
  <td align="center">53.6</td>
  <td align="center">42.9</td>
  <td align="center">35.8</td>
  <td align="center">50.6</td>
  <td align="center">45.7</td>
  <td align="center"><strong>50.6</strong></td>
  <td align="center"><strong>42.5</strong></td>
  <td align="center"><strong>46.5</strong></td>
  <td align="center"><strong>75.9</strong></td>
  <td align="center">63.0</td>
  <td align="center">69.4</td>
</tr>
<tr>
  <td><strong>Exaone-3.5-2.4B-inst</strong></td>
  <td align="center">64.0</td>
  <td align="center"><strong>67.1</strong></td>
  <td align="center"><strong>44.4</strong></td>
  <td align="center">61.3</td>
  <td align="center"><strong>59.2</strong></td>
  <td align="center">43.5</td>
  <td align="center">42.4</td>
  <td align="center">43.0</td>
  <td align="center">65.4</td>
  <td align="center"><u>74.0</u></td>
  <td align="center">68.9</td>
</tr>
<tr>
  <td><strong>Mi:dm 2.0-Mini-inst</strong></td>
  <td align="center"><u>66.4</u></td>
  <td align="center">61.4</td>
  <td align="center">36.7</td>
  <td align="center"><u>70.8</u></td>
  <td align="center">58.8</td>
  <td align="center">45.1</td>
  <td align="center">42.4</td>
  <td align="center">43.8</td>
  <td align="center"><u>73.3</u></td>
  <td align="center"><strong>74.0</strong></td>
  <td align="center"><strong>73.6</strong></td>
</tr>

<!-- Spacer row -->
<tr><td colspan="13"> </td></tr>

<!-- Large Models -->
<tr>
  <td><strong>Qwen3-14B</strong></td>
  <td align="center"><u>72.4</u></td>
  <td align="center">65.7</td>
  <td align="center"><u>49.8</u></td>
  <td align="center">68.4</td>
  <td align="center">64.1</td>
  <td align="center"><u>55.4</u></td>
  <td align="center"><u>54.7</u></td>
  <td align="center"><u>55.1</u></td>
  <td align="center"><strong>83.6</strong></td>
  <td align="center">71</td>
  <td align="center"><u>77.3</u></td>
</tr>
<tr>
  <td><strong>Llama-3.1-8B-inst</strong></td>
  <td align="center">43.2</td>
  <td align="center">36.4</td>
  <td align="center">33.8</td>
  <td align="center">49.5</td>
  <td align="center">40.7</td>
  <td align="center">33.0</td>
  <td align="center">36.7</td>
  <td align="center">34.8</td>
  <td align="center">60.1</td>
  <td align="center">57</td>
  <td align="center">58.5</td>
</tr>
<tr>
  <td><strong>Exaone-3.5-7.8B-inst</strong></td>
  <td align="center">71.6</td>
  <td align="center"><u>69.3</u></td>
  <td align="center">46.9</td>
  <td align="center"><u>72.9</u></td>
  <td align="center"><u>65.2</u></td>
  <td align="center">52.6</td>
  <td align="center">45.6</td>
  <td align="center">49.1</td>
  <td align="center">69.1</td>
  <td align="center"><u>79.6</u></td>
  <td align="center">74.4</td>
</tr>
<tr>
  <td><strong>Mi:dm 2.0-Base-inst</strong></td>
  <td align="center"><strong>89.6</strong></td>
  <td align="center"><strong>86.4</strong></td>
  <td align="center"><strong>56.3</strong></td>
  <td align="center"><strong>81.5</strong></td>
  <td align="center"><strong>78.4</strong></td>
  <td align="center"><strong>57.3</strong></td>
  <td align="center"><strong>58.0</strong></td>
  <td align="center"><strong>57.7</strong></td>
  <td align="center"><u>82</u></td>
  <td align="center"><strong>89.7</strong></td>
  <td align="center"><strong>85.9</strong></td>
</tr>
</table>

<!-- second half table-->
<table>
<tr>
  <th rowspan="2" align="center">Model</th>
  <th colspan="5" align="center">Comprehension</th>
  <th colspan="5" align="center">Reasoning</th>
</tr>
<tr>
  <th align="center">K-Prag<sup>*</sup></th>
  <th align="center">K-Refer-Hard<sup>*</sup></th>
  <th align="center">Ko-Best</th>
  <th align="center">Ko-Sovereign<sup>*</sup></th>
  <th align="center">Avg.</th>
  <th align="center">Ko-Winogrande</th>
  <th align="center">Ko-Best</th>
  <th align="center">LogicKor</th>
  <th align="center">HRM8K</th>
  <th align="center">Avg.</th>
</tr>

<!-- Small Models -->
<tr>
  <td><strong>Qwen3-4B</strong></td>
  <td align="center"><strong>73.9<strong></td>
  <td align="center">56.7</td>
  <td align="center"><strong>91.5</strong></td>
  <td align="center"><strong>43.5</strong></td>
  <td align="center"><strong>66.6</strong></td>
  <td align="center"><strong>67.5</strong></td>
  <td align="center"><strong>69.2</strong></td>
  <td align="center">5.6</td>
  <td align="center"><strong>56.7</strong></td>
  <td align="center"><strong>43.8</strong></td>
</tr>
<tr>
  <td><strong>Exaone-3.5-2.4B-inst</strong></td>
  <td align="center">68.7</td>
  <td align="center"><strong>58.5</strong></td>
  <td align="center"><u>87.2</u></td>
  <td align="center">38.0</td>
  <td align="center"><u>62.5</u></td>
  <td align="center">60.3</td>
  <td align="center">64.1</td>
  <td align="center">7.4</td>
  <td align="center">38.5</td>
  <td align="center">36.7</td>
</tr>
<tr>
  <td><strong>Mi:dm 2.0-Mini-inst</strong></td>
  <td align="center">69.5</td>
  <td align="center">55.4</td>
  <td align="center">80.5</td>
  <td align="center">42.5</td>
  <td align="center">61.9</td>
  <td align="center"><u>61.7</u></td>
  <td align="center"><u>64.5</u></td>
  <td align="center"><strong>7.7</strong></td>
  <td align="center"><u>39.9</u></td>
  <td align="center"><u>37.4</u></td>
</tr>

<!-- Visual Spacer -->
<tr><td colspan="11"> </td></tr>

<!-- Large Models -->
<tr>
  <td><strong>Qwen3-14B</strong></td>
  <td align="center"><strong>86.7</strong></td>
  <td align="center"><strong>74.0</strong></td>
  <td align="center">93.9</td>
  <td align="center">52.0</td>
  <td align="center"><strong>76.8</strong></td>
  <td align="center"><strong>77.2</strong></td>
  <td align="center"><strong>75.4</strong></td>
  <td align="center">6.4</td>
  <td align="center"><strong>64.5</strong></td>
  <td align="center"><strong>48.8</strong></td>
</tr>
<tr>
  <td><strong>Llama-3.1-8B-inst</strong></td>
  <td align="center">59.9</td>
  <td align="center">48.6</td>
  <td align="center">77.4</td>
  <td align="center">31.5</td>
  <td align="center">51.5</td>
  <td align="center">40.1</td>
  <td align="center">26.0</td>
  <td align="center">2.4</td>
  <td align="center">30.9</td>
  <td align="center">19.8</td>
</tr>
<tr>
  <td><strong>Exaone-3.5-7.8B-inst</strong></td>
  <td align="center"><u>73.5</u></td>
  <td align="center"><u>61.9</u></td>
  <td align="center"><u>92.0</u></td>
  <td align="center">44.0</td>
  <td align="center">67.2</td>
  <td align="center">64.6</td>
  <td align="center">60.3</td>
  <td align="center"><strong>8.6</strong></td>
  <td align="center">49.7</td>
  <td align="center">39.5</td>
</tr>
<tr>
  <td><strong>Mi:dm 2.0-Base-inst</strong></td>
  <td align="center"><u>86.5</u></td>
  <td align="center"><u>70.8</u></td>
  <td align="center"><strong>95.2</strong></td>
  <td align="center"><strong>53.0</strong></td>
  <td align="center"><u>76.1</u></td>
  <td align="center"><u>75.1</u></td>
  <td align="center"><u>73.0</u></td>
  <td align="center"><strong>8.6</strong></td>
  <td align="center"><u>52.9</u></td>
  <td align="center"><u>44.8</u></td>
</tr>
</table>

`*` indicates KT proprietary evaluation resources.

<br>


#### English


<table>
<tr>
  <th rowspan="2" align="center">Model</th>
  <th align="center">Instruction</th>
  <th colspan="4" align="center">Reasoning</th>
  <th align="center">Math</th>
  <th align="center">Coding</th>
  <th colspan="3" align="center">General Knowledge</th>
</tr>
<tr>
  <th align="center">IFEval</th>
  <th align="center">BBH</th>
  <th align="center">GPQA</th>
  <th align="center">MuSR</th>
  <th align="center">Avg.</th>
  <th align="center">GSM8K</th>
  <th align="center">MBPP+</th>
  <th align="center">MMLU-pro</th>
  <th align="center">MMLU</th>
  <th align="center">Avg.</th>
</tr>

<!-- Small Models -->
<tr>
  <td><strong>Qwen3-4B</strong></td>
  <td align="center"><u>79.7</u></td>
  <td align="center"><strong>79.0</strong></td>
  <td align="center"><u>39.8</u></td>
  <td align="center"><strong>58.5</strong></td>
  <td align="center"><strong>59.1</strong></td>
  <td align="center"><strong>90.4</strong></td>
  <td align="center"><u>62.4</u></td>
  <td align="center">-</td>
  <td align="center"><strong>73.3</strong></td>
  <td align="center"><strong>73.3</strong></td>
</tr>
<tr>
  <td><strong>Exaone-3.5-2.4B-inst</strong></td>
  <td align="center"><strong>81.1</strong></td>
  <td align="center">46.4</td>
  <td align="center">28.1</td>
  <td align="center">49.7</td>
  <td align="center">41.4</td>
  <td align="center"><u>82.5</u></td>
  <td align="center">59.8</td>
  <td align="center">-</td>
  <td align="center">59.5</td>
  <td align="center">59.5</td>
</tr>
<tr>
  <td><strong>Mi:dm 2.0-Mini-inst</strong></td>
  <td align="center">73.6</td>
  <td align="center"><u>44.5</u></td>
  <td align="center">26.6</td>
  <td align="center"><u>51.7</u></td>
  <td align="center"><u>40.9</u></td>
  <td align="center">83.1</td>
  <td align="center"><strong>60.9</strong></td>
  <td align="center">-</td>
  <td align="center">56.5</td>
  <td align="center">56.5</td>
</tr>

<tr><td colspan="11">&nbsp;</td></tr>

<!-- Large Models -->
<tr>
  <td><strong>Qwen3-14B</strong></td>
  <td align="center"><u>83.9</u></td>
  <td align="center"><strong>83.4</strong></td>
  <td align="center"><strong>49.8</strong></td>
  <td align="center"><strong>57.7</strong></td>
  <td align="center"><strong>63.6</strong></td>
  <td align="center">88.0</td>
  <td align="center">73.4</td>
  <td align="center"><strong>70.5</strong></td>
  <td align="center"><strong>82.7</strong></td>
  <td align="center"><strong>76.6</strong></td>
</tr>
<tr>
  <td><strong>Llama-3.1-8B-inst</strong></td>
  <td align="center">79.9</td>
  <td align="center"><u>60.3</u></td>
  <td align="center">21.6</td>
  <td align="center">50.3</td>
  <td align="center">44.1</td>
  <td align="center">81.2</td>
  <td align="center"><strong>81.8</strong></td>
  <td align="center">47.6</td>
  <td align="center"><u>70.7</u></td>
  <td align="center"><u>59.2</u></td>
</tr>
<tr>
  <td><strong>Exaone-3.5-7.8B-inst</strong></td>
  <td align="center">83.6</td>
  <td align="center">50.1</td>
  <td align="center"><u>33.1</u></td>
  <td align="center"><u>51.2</u></td>
  <td align="center"><u>44.8</u></td>
  <td align="center">81.1</td>
  <td align="center">79.4</td>
  <td align="center">40.7</td>
  <td align="center">69.0</td>
  <td align="center">54.8</td>
</tr>
<tr>
  <td><strong>Mi:dm 2.0-Base-inst</strong></td>
  <td align="center"><strong>84.0</strong></td>
  <td align="center">77.7</td>
  <td align="center">33.5</td>
  <td align="center">51.9</td>
  <td align="center">54.4</td>
  <td align="center"><strong>91.6</strong></td>
  <td align="center"><u>77.5</u></td>
  <td align="center"><u>53.3</u></td>
  <td align="center">73.7</td>
  <td align="center">63.5</td>
</tr>
</table>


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
