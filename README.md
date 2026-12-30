# 第 28 毫秒

**[先猜一次](https://damocles1-study.github.io/frame-queue-lab/)** · [直接看第 28 毫秒](https://damocles1-study.github.io/frame-queue-lab/#tie) · [下载离线实验和 Python 复算程序](https://github.com/Damocles1-study/frame-queue-lab/releases/download/v1.0.0-demo/Frame-Queue-Lab.zip) · [校验文件](https://github.com/Damocles1-study/frame-queue-lab/releases/download/v1.0.0-demo/SHA256SUMS.txt)

一台推理机，一个等待位。第 3 件刚到，第 1 件恰好结束。程序先处理哪一个事件，决定了相机送来的这帧图像能不能进队。

[![已选“完成数会变”，画面显示第三件到机前的排队情况和两组结果](docs/screenshots/arrival.png)](https://damocles1-study.github.io/frame-queue-lab/)

*试着改一项参数。来件前的队列、机器里正在处理的工件，都会跟着变。这里的工件和时序全部由程序合成。*

## P95 从 63 ms 降到 53 ms，快了吗？

点开[逐事件回放](https://damocles1-study.github.io/frame-queue-lab/#tie)，停在两行高亮记录上。

[![第 28 毫秒，A 先完成第一件，B 先收到第三件，右侧标出丢帧](docs/screenshots/admission.png)](https://damocles1-study.github.io/frame-queue-lab/#tie)

*A 先把第 2 件送进机器，空出的等待位给了第 3 件。B 先收件，队列还满着，第 3 件当场丢掉。*

两边推理一次都用 20 ms。右边的报表更好看，因为延迟最长的那件没进统计。再把推理时间[减到 19 ms](https://damocles1-study.github.io/frame-queue-lab/#control)，两边都能完成 3 件，P95 都是 60 ms。

## 连完成数也一样呢？

[换成 22 件、每件 11 ms](https://damocles1-study.github.io/frame-queue-lab/#same)。两次都是 **21 件完成，P95 为 44 ms**。展开逐件对照，勾选「只看不同件」，整张表就剩了两行。

[![第 118 毫秒首次分歧，逐件表只保留 0012 和 0013](docs/screenshots/identities.png)](https://damocles1-study.github.io/frame-queue-lab/#compare)

*先腾位，漏掉 0013。先收件，漏掉 0012。如果要回头找出哪件没检测，得留下工件号。*

## 换一种算法复查

网页按事件发生时间模拟收件与完工。[Python 程序](verify.py)不用事件队列。它保留已接收工件的完工时刻，检查新工件到来时还有多少件在系统里。若先腾位，只数比到达时刻晚的完工记录。若先收件，还要把恰好同刻完工的那件算进去。

[![导入 Python 生成的回执，浏览器核对 200 组结果并列出两组容易忽略的例子](docs/screenshots/recheck.png)](https://damocles1-study.github.io/frame-queue-lab/#grid)

*在[200 组对照](https://damocles1-study.github.io/frame-queue-lab/#grid)中，100 组名单相同，20 组完成数有变，78 组完成数相同但名单和 P95 都变了。还剩 2 组只变了名单。另一个例子是 [24 件、12 ms、3 个等待位](https://damocles1-study.github.io/frame-queue-lab/#other)。*

1. 解压离线包，双击打开 `index.html`，点「导出 200 组回执」。网页可以单独离线运行。
2. 在同一目录运行 `python3 -I -B verify.py`。Windows 可以用 `py -3 -I -B verify.py`。需要 Python 3.8 及以上，无第三方依赖。
3. 点「选择回执复算」，分别选刚才导出的 `Q28-web.json` 和新生成的 `Q28-python-01.json`。已有同名文件时，Python 会依次改用下一个编号。

回执按固定的参数顺序存储完成数、完成件 P95 和丢帧件号。网页只读取主动选择的原始 JSON，大小上限 64 KiB。算法标记只是说明，无法证明来自哪台机器。选择记录保留在当前页面，刷新清空。

### 复跑测试

下载或克隆源码，在根目录执行以下命令。第二条还需要 Node.js 18 或以上版本。

```sh
python3 -I -B tests/check.py
node tests/events.cjs
```

Python 检查已知样例、参数覆盖、件数守恒和回执防覆盖。Node 取出网页实际运行的模型，核对 400 条事件轨迹，再逐行比对 Python 回执，并测试缺字段、重复键和被修改的结果。

这项实验从栖山的一道排队练习延伸而来。每 10 ms 上料，8 ms 后到机，推理结束再过 15 ms 显示。P95 从完成件的端到端延迟中取升序第 `ceil(0.95 × 完成数)` 项。这里没有连接真实相机或运行视觉模型，网格里各类结果的占比也不能用来估算现场丢帧率。
