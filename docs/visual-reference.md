# 汇报图表与排版

统计图直接读取全量 ADS，独立导出 PNG、SVG 和 PDF。图内保留坐标、单位、图例及必要标注，范围、计算方法和分析解释放在图外。人数使用万人、次数使用万次，概览使用亿次。

参考 AntV 官方的标题与注释、坐标轴规范，减少重复标题、密集日期和旋转刻度。参考快手2025年第二季度演示材料的中文大数、短结论和主图布局；软件、硬件及运行机制分别绘图。课程报告沿用老师模板的八章结构，正文宋体12磅、22磅行距，字段表10.5磅，表格居中并重复表头。

实际查阅资料：

- [AntV 标题与注释](https://antv.antgroup.com/zh/specification/module/titleNote/)
- [AntV 坐标轴](https://antv.antgroup.com/zh/specification/module/axis/)
- [快手2025年第二季度及中期业绩材料](https://ir.kuaishou.com/zh-hans/events/event-details/kuaishoukeji2025niandierjidujizhongqiyejidianhuahuiyi)
- 课程文档模板、全球电动汽车分析汇报、用户提供的论文排版示例。

构建入口为 `bin/export_figures.py`、`bin/draw_complete_models.py`、`bin/draw_briefing_diagrams.py`、`bin/prepare_feishu_slides.py`、`bin/build_report.py` 和 `bin/build_presentation.mjs`。飞书幻灯片按页保存原生 XML，折线与条形图使用原生图表，字段说明使用原生表格。
