# 来源与使用边界

本库原创电路、生成器、文档及公开测试摘要采用 [Apache License 2.0](LICENSE)。器件名称、端序与模型参数接口用于连接 [ICsprout55](https://github.com/openecos-projects/icsprout55-pdk) 和社区工具适配环境。第三方材料适用各自的授权条款。

`physical.py`、`pv.sh`、`pex.py`、`connectivity.py`、`reduce.py` 和 `mismatch.py` 改编自同项目 Apache-2.0 授权的 [ics55_ecos_por 3491f43](https://github.com/XHTimmo/ics55_ecos_por/tree/3491f43)，已修改宏接口、参数化布局、模型适配和连接检查。原项目[交付声明](https://github.com/XHTimmo/ics55_ecos_por/blob/3491f43/NOTICE.md)适用其原始材料。

`ref_interface.py` 由 Apache-2.0 授权的 [ics55_ecos_bgr 94a9212](https://github.com/XHTimmo/ics55_ecos_bgr/tree/94a9212) 的接口生成器改编，使用下游电路定义的宏名、端口和边界。`refbench.py` 联测时调用该项目的仿真工具与带隙网表生成器。

本仓库不分发 PDK、工艺模型、原始仿真日志、完整器件扫描数据、第三方符号库、商业工具或凭据。生成的 `.sch` 通过符号路径引用本地库。公开汇总数据供前期设计评估，未经过流片签核。
