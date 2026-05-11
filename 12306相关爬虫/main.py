# 12306 铁路信息查询系统 — 统一调度入口

import sys

# 功能菜单配置：编号 -> (显示名称, 模块文件名)
MODULES = {
    "1": ("起售时间查询", "起售时间"),
    "2": ("列车时刻表查询", "列车时刻表"),
    "3": ("车站查询", "车站查询"),
}


def show_menu():
    """显示菜单"""
    print("\n" + "=" * 50)
    print("  12306 铁路信息查询系统")
    print("=" * 50)
    for key, (name, _) in MODULES.items():
        print(f"  {key}. {name}")
    print("  0. 退出系统")
    print("=" * 50)


def main():
    """主循环：显示菜单，等待用户选择，调用对应模块"""
    while True:
        show_menu()
        choice = input("请选择功能: ").strip()

        if choice == "0":
            print("感谢使用，再见！")
            break

        if choice in MODULES:
            name, module_name = MODULES[choice]
            try:
                # 动态导入对应模块并调用其 main() 函数
                __import__(module_name)
                mod = sys.modules[module_name]
                if hasattr(mod, "main"):
                    mod.main()
                else:
                    print(f"错误：{module_name} 模块缺少 main() 函数")
            except ImportError as e:
                print(f"错误：无法加载模块 {module_name} — {e}")
            except Exception as e:
                print(f"错误：执行 {name} 时出现异常 — {e}")
        else:
            print("无效选择，请输入 0-3 之间的数字")


if __name__ == "__main__":
    main()
