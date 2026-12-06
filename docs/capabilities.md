# 现在可以检查什么？ / Evidence map

此表对应仓库里的公开案例，依据是源代码和参考输出。修改物理代码时请同时更新相关行。项目的研究领域比当前实现更广。

| 问题 / Question | 现有依据 / Evidence | 仍可贡献 / Open question |
|---|---|---|
| 计算中断后能接着跑吗？ Restart | [断点测试](../outer/check.py) 比较同机恢复后的数组和历史 | 其他平台是否也通过？ Compare platforms. |
| 热量去了哪里？ Heat | [热接触和两侧收支](../outer/bath.py)，[参考数值](reference.json) | 能用独立解析解核对热流符号与大小吗？ Check against an independent solution. |
| 空气中的水会凝结吗？ Vapour | [降温对照](../outer/check.py) 检查水汽减少 | 同时改变几个因素会妨碍归因吗？ Isolate one variable. |
| 光照和流动怎样影响温度？ Light and flow | [场景假设](physics-zh.md) 描述单程吸光和弱浮力流 | 找到边界相近、有许可的实测曲线。Find comparable measurements. |
| 两个区域能交换什么？ Coupling | 当前接口只交换热量，域内示踪输运不代表跨域传质 | 如何独立验证未来的跨域通量？ Test interface conservation. |
| 恢复就等于自主维持吗？ Recovery | 现有检查没有证明自主维持或生命涌现 | 用被动过程检验误判。Test passive alternatives. |

### 读懂一条结果 / Read one result

在 [参考文件](reference.json) 中找 `final.contact`。它记录模拟的累计接触热量，单位是焦耳。乘以十亿得到约 189 纳焦。它是给定工况的模拟输出，不能作为真实测量，也不能复制成自己的复现结果。

The reference contact energy is a simulation output, not a measurement or your own run. [Start here](start.md) · [Evidence standard](world-standard.md) · [Other fields](../README.md)
