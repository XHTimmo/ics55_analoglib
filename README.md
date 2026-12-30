# ICS55 AnalogLib

[A-IP](https://github.com/XHTimmo/A-IP) 的可参数化模拟基础单元库，首版面向 3.3 V 电路和带隙基准开发。提供 12 个可组合的子电路、可编辑的 Xschem 原理图和符号、结构化目录、DC 测试平台与 gm/Id 初选工具。提供前仿视图和覆盖全部默认单元的工艺版图测试结构。

## 直接使用

- [cells.json](views/cells.json) 给出有序端口、生成参数和视图位置。[analoglib.sp](views/analoglib.sp) 包含全部子电路，顶层加载一次，并另行加载工艺模型。
- [Xschem 视图](views/xschem) 依赖社区 `ics55_pr` 符号。将该目录加入 `XSCHEM_LIBRARY_PATH`，从 `.sym` 下钻到 `.sch`。用 Xschem 导出层次网表时避免再次包含同名 SPICE 定义。
- [五管 OTA 示例](ota_demo.cir) 用一个 NMOS 差分对、一个 PMOS 电流镜和一个 NMOS 尾电流镜组成，含额外的偏置复制管。`make characterize` 会补齐模型与电源并运行。

```spice
* In a top-level deck with ICS55 models loaded
.include views/analoglib.sp
VDD rail 0 3.3
Iref rail ref 10u
Vout drain 0 1.65
Xsink ref drain 0 0 al55_nmos_mirror
.op
```

## 单元与接口

名称统一加 `al55_`。`sub` 接公共地，MOS 的 `bulk` 需按工艺接到合适的井或衬底电位。所有端口顺序与网表一致。

| 名称 | 端口顺序 | 工作条件 |
|---|---|---|
| `nmos_mirror`、`pmos_mirror` | `ref out src bulk` | 外部设定参考电流，默认 1∶1，输出并联 N 个单元 |
| `nmos_diffpair`、`pmos_diffpair` | `inp inn dp dn tail bulk` | `dp` 对应 `inp`，外接尾电流和负载 |
| `active_load` | `dp dn bias vdd` | 共栅偏置的两支 PMOS 电流源，外部驱动 `bias` |
| `pnp_ratio_array` | `e1 en sub` | 相同垂直 PNP 并联形成 1∶N 面积比，基极和集电极接 `sub` |
| `ptat_core` | `unit bank sub` | 外部注入等电流，取 `V(unit)−V(bank)`，无单端缓冲或偏置环 |
| `ctat_core` | `vbe sub` | 外部正向偏置，读发射极相对衬底的电压 |
| `resistor_ratio` | `hi tap lo sub` | 上下段 N∶1，空载分压 1/(N+1) |
| `trim_resistor` | `hi lo b0 b1 b2 sub` | 低侧使用。高电平分别旁路 1、2、4 段，保留一段固定电阻，码越大阻值越小 |
| `transmission_gate` | `a b en enb vdd vss` | 双向开关，外部提供互补使能，`en` 高、`enb` 低导通 |
| `startup_cell` | `bias ready vdd sub` | `ready` 低时通过 PMOS 与四段串联电阻提供启动电流。需要外部就绪检测及保持，未验证自偏置环启动 |

## 生成与验证

Python 3.10+ 和 GNU Make 即可运行 `make test`，检查生成一致性、拓扑、参数、异常数据、查询及报告指纹。自定义配置示例会写到独立目录。

```sh
make test
mkdir -p build
printf '%s\n' '{"pnp_ratio":16,"mirror_ratio":2,"length_um":2}' > build/custom.json
python3 analoglib.py --config build/custom.json --out build/custom
```

参数作用于整套库。`wn_um`、`wp_um`、`length_um` 默认 4、8、1 µm，`rw_um`、`rl_um` 默认 0.6、20 µm，`mirror_ratio`、`pnp_ratio`、`resistor_ratio` 默认 1、8、4。比例上限 64，PNP 至少 2，其余至少 1。生成器只检查数值有效性，尺寸须另查 PDK。不同配置使用同名子电路，同一仿真加载一套。`make generate` 重建仓库默认视图，修改前请保留手工编辑。

模拟验证请复制 `local.mk.example` 为 `local.mk`，配置本机工具与 ngspice 适配模型。模型入口须支持 `tt/ss/ff` 与 `_mos`、`_bjt`、`_res` 组合的库段，以及 `nmod3p3_lp`、`pmod3p3_lp`、`vpnp1p2_2x_lp` 和 `re_ppo_sab_3t` 接口。

```sh
make schematic      # 逐张导出，比较端口、器件模型、连线和参数
make characterize   # 默认参数的 27 组 DC 测试和 gm/Id 扫描
python3 size.py n --length 1 --gm-id 15 --current-ua 10
make verify         # 默认视图的完整回归
```

`build/dc/gm_id.csv` 记录 NMOS/PMOS 在 L=0.5、1、2 µm，|VDS|=VDD/2，VBS=0 下的扫描。|VGS| 从 0 扫至 2 V，步长 10 mV，中心差分计算 gm，去掉端点及电流低于 1 nA 的点。`size.py` 默认 TT、27 °C、3.3 V，可传 `--corner`、`--temp` 和 `--supply`。工具选最近的 gm/Id 样本，按电流密度线性估算宽度，拒绝越界目标。宽度、指数量、寄生和实际 VDS 改变后须复仿。

## 首版验证结果与限制

[DC 汇总](reports/summary.csv) · [运行信息](reports/run.json) · [检查代码](characterize.py)

ngspice 44.2，TT/SS/FF 三组同向 MOS、BJT、电阻角，−40/27/125 °C，3.0/3.3/3.6 V，共 27 组通过功能筛查。TT、27 °C、3.3 V 的主要结果如下。

| 测试 | 结果 |
|---|---|
| 10 µA 参考，输出固定半电源，NMOS / PMOS 镜像 | 10.432 / 10.233 µA |
| 20 µA 尾电流，±10 mV 差分，NMOS / PMOS 差分跨导 | 102.0 / 86.8 µS |
| 1 µA 等流偏置，1∶8 PNP 的 VBE / ΔVBE | 704.78 / 54.77 mV |
| 修调串两端 100 mV，码 0 → 7 | 208.88 → 28.37 kΩ，逐码下降 |
| 半电源附近压差 10 mV，传输门导通电阻 | 1.284 kΩ |
| `bias` 固定 0.5 V，启动支路导通电流 | 26.50 µA |
| OTA 共模半电源、零差分输出、±1 mV 有限差分增益 | 2.496 V、135.1 V/V |

模型在每组仿真均产生告警。ngspice 忽略部分参数（如 `aigs`、`bex`、`gap1`），将 KVSAT 从 1.1 限制到 1.0，并提示 Eta0、Moin 异常。温度趋势、漏电、精度等需用受支持的模型及仿真器复核。`run.json` 的模型摘要仅覆盖入口文件。原始网表、波形、日志与尺寸表保留在本机 `build/dc/`。

单元级直流表未覆盖独立混合工艺角、失配、瞬态启动、噪声、环路稳定性或实硅。定制参数需单独验证。3.6 V 扫描不能证明器件可靠性或 5 V 兼容性。

## 组合与版图工具

`circuit.Circuit` 按目录端序实例化、展开并检查单元。`physical.Macro` 提供 OD33 MOS、中心 1∶8 PNP、三层 MOM、电阻串、衬底环和金属布线方法。放置顺序、间距和匹配方式由具体电路确定。`mismatch.py` 生成可重复的局部失配实例。`pv.sh`、`pex.py`、`connectivity.py` 和 `reduce.py` 供下游宏执行物理验证、五角 RC 提取、连接图检查及降阶。用法见 [ICS55 BGR](https://github.com/XHTimmo/ics55_bgr)。

```python
from circuit import Circuit
from analoglib import Params

c = Circuit('delta_be', 'small large g')
c.use('pair', 'ptat_core', 'small large g', Params(pnp_ratio=8))
c.write('build/example')
```

配置本机 `COMMUNITY` 和 `PHYS_PYTHON` 后执行 `make pv`。`fixture.py` 在一个 160 × 88 µm 的无 PAD 测试块中实例化 12 个单元，共 52 个器件、32 个端口。分压抽头同时驱动启动支路的检测输入，让 LVS 在串联合并时保留抽头。社区块级 DRC 和天线检查无标记，LVS 匹配。33 个 ERC 提示包括 19 个 PNP 基极接地和 14 个单边供电路径提示，未获工艺豁免。该测试块用于检查生成链路，不能直接作为独立单元版图库签核。

## 带使能的参考源调节电路

`regulator.py` 组合 NMOS 差分对、PMOS 有源负载、高侧输出和串联 RC 补偿。输出端口、反馈节点、补偿和偏置由调用方选择。电压缓冲器让输出直接反馈；电流基准让独立检测支路反馈，再用匹配管复制电流。`en` 拉低只关闭输出上拉，内部偏置仍工作。参数改变后必须在目标负载下重新检查稳定性。

`ref.mk` 和 `ref*.py` 是两个下游参考源共用的生成、联测、版图、接口与打包工具，从各自子库目录运行。离线检查依赖 AnalogLib，模拟联测还需同级 BGR。具体测试边界见 [VREF](https://github.com/XHTimmo/ics55_vref) 与 [IREF](https://github.com/XHTimmo/ics55_iref)。

## 常开域宏复建

`boot.mk` 和 `boot_release.py` 供同级 [LSI](https://github.com/XHTimmo/ics55_lsi) 和 [AON](https://github.com/XHTimmo/ics55_aon) 复用。从目标宏目录运行 `make test` 检查默认视图、端序、指纹、角覆盖和公开结果；`make verify` 在授权环境重建物理视图、五角提取与仿真，并将本地交付文件按清单打包。打包成功并不关闭 ERC 提示。AON 宏的物理边界不含外接启动支路。

## 许可

公开原创内容采用 [Apache-2.0](LICENSE)。工艺模型、第三方符号、规则与工具由使用者在授权环境提供，详见 [NOTICE.md](NOTICE.md)。
