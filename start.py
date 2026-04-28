#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人记账助手启动脚本
"""

import sys
import os

# 检查依赖
def check_dependencies():
    """检查必需的依赖包"""
    missing_deps = []
    
    try:
        import PyQt5
    except ImportError:
        missing_deps.append("PyQt5")
    
    try:
        import cryptography
    except ImportError:
        missing_deps.append("cryptography")
    
    if missing_deps:
        print("错误：缺少必需的依赖包:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\n请运行以下命令安装依赖:")
        print("  pip install PyQt5 cryptography")
        print("\n或者安装所有可选依赖:")
        print("  pip install -r requirements.txt")
        return False
    
    return True


def main():
    """主函数"""
    print("=" * 50)
    print("      个人记账助手")
    print("=" * 50)
    print()
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    print("检查依赖... 通过")
    print("启动应用程序...")
    print()
    
    # 导入主模块并运行
    try:
        from main import main as run_main
        run_main()
    except Exception as e:
        print(f"错误: 应用程序启动失败 - {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
