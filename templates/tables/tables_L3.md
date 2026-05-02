# Tables — Level 3 (Complex)

This document contains a table with multi-level HTML headers, inline LaTeX formulas in cells, Unicode special characters, and a column with mixed value types including missing data markers.

The table below presents a detailed comparison of document extraction systems across structural element categories. Performance is reported using $F_1 = \frac{2PR}{P+R}$ for each element type.

<table>
<thead>
  <tr>
    <th rowspan="2">System</th>
    <th rowspan="2">Paradigm</th>
    <th colspan="3">Structural Elements</th>
    <th colspan="2">Formula Handling</th>
  </tr>
  <tr>
    <th>Tables</th>
    <th>Lists</th>
    <th>Headings</th>
    <th>Inline</th>
    <th>Block</th>
  </tr>
</thead>
<tbody>
  <tr>
    <td>Docling 2.0</td>
    <td rowspan="2">Pipeline</td>
    <td>84.3</td>
    <td>91.2</td>
    <td>96.5</td>
    <td>61.4</td>
    <td>45.7</td>
  </tr>
  <tr>
    <td>MinerU 1.3</td>
    <td>86.1</td>
    <td>89.7</td>
    <td>95.8</td>
    <td>58.9</td>
    <td>42.3</td>
  </tr>
  <tr>
    <td>SmolDocling</td>
    <td>VLM</td>
    <td>79.4</td>
    <td>85.3</td>
    <td>93.1</td>
    <td>74.2</td>
    <td>68.5</td>
  </tr>
  <tr>
    <td>MonkeyOCR</td>
    <td>Hybrid</td>
    <td>88.7</td>
    <td>90.1</td>
    <td>97.2</td>
    <td>76.8</td>
    <td>71.3</td>
  </tr>
  <tr>
    <td>GOT-OCR 2.0</td>
    <td rowspan="2">VLM</td>
    <td>75.2</td>
    <td>88.6</td>
    <td>94.4</td>
    <td>79.5</td>
    <td>73.1</td>
  </tr>
  <tr>
    <td>InternVL-Doc</td>
    <td>80.1</td>
    <td>87.4</td>
    <td>95.0</td>
    <td>81.2</td>
    <td>75.6</td>
  </tr>
  <tr>
    <td>LayoutLMv3</td>
    <td>Pipeline</td>
    <td>82.5</td>
    <td>90.3</td>
    <td>97.0</td>
    <td>—</td>
    <td>—</td>
  </tr>
  <tr>
    <td>Nougat 0.1</td>
    <td>VLM</td>
    <td>71.3</td>
    <td>83.1</td>
    <td>92.6</td>
    <td>82.4</td>
    <td>78.9</td>
  </tr>
</tbody>
</table>

_Table 1: $F_1$ scores (%) on the synthetic benchmark. Values ≥ 85.0 exceed the strong baseline threshold. Missing entries (—) indicate the system does not support formula extraction. All scores reported at confidence level ±1.5%._
