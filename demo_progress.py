"""三阶段设备测试进度演示（基于仓库内的 tqdm，无额外依赖）。

用法：
    python demo_progress.py                 # 默认每阶段 50 步
    python demo_progress.py --total 200     # 自定义步数
    python demo_progress.py --total 20 --fails 2

设计目的：验证 fork 下来的 tqdm 能在本地直接使用，同时给出一个
“命令行批量测试 + 实时进度 + 结果汇总” 的可复用骨架。
"""

import argparse
import time

from tqdm import tqdm

STAGES = ["枚举设备", "读写配置空间", "校验结果"]


def run_stage(name: str, total: int, fails: int, bar_format: str) -> dict:
    ok = fail = 0
    with tqdm(range(total), desc=f"{name:<8}", ncols=80, bar_format=bar_format) as bar:
        for i in bar:
            time.sleep(0.005)  # 模拟单次操作耗时
            if fails and i < fails:
                fail += 1
                bar.set_postfix_str(f"FAIL={fail}", refresh=False)
            else:
                ok += 1
    return {"stage": name, "ok": ok, "fail": fail, "total": total}


def main() -> None:
    ap = argparse.ArgumentParser(description="阶段化测试进度演示")
    ap.add_argument("--total", type=int, default=50, help="每阶段步数")
    ap.add_argument("--fails", type=int, default=0, help="前 N 步注入失败，用于演示异常路径")
    args = ap.parse_args()

    bar_format = "{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]"
    started = time.time()
    results = [run_stage(s, args.total, args.fails, bar_format) for s in STAGES]
    cost = time.time() - started

    print("\n" + "-" * 52)
    print(f"{'阶段':<10}{'通过':>6}{'失败':>6}{'合计':>6}")
    for r in results:
        print(f"{r['stage']:<10}{r['ok']:>8}{r['fail']:>8}{r['total']:>8}")
    print("-" * 52)
    all_ok = sum(r["ok"] for r in results)
    all_fail = sum(r["fail"] for r in results)
    print(f"总计 {all_ok + all_fail} 项，通过 {all_ok}，失败 {all_fail}，耗时 {cost:.2f}s")
    print("结论：", "PASS" if all_fail == 0 else "FAIL")


if __name__ == "__main__":
    main()
