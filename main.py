"""
校园社团活动管理系统 - 主入口

功能模块:
- data_manage.py: 数据管理层，负责数据持久化
- activity_core.py: 活动业务层，处理活动相关业务逻辑
- user_core.py: 用户业务层，处理用户相关业务逻辑
- console_ui.py: 交互层，负责控制台界面和用户交互
"""

from data_manage import load_data, save_data, update_activity_status
from console_ui import run


def initialize_system():
    """
    系统初始化
    - 加载数据
    - 更新所有活动状态
    - 保存更新后的数据
    """
    print("正在初始化系统...")
    
    # 加载数据
    data, success = load_data()
    if not success:
        print("数据加载失败，使用初始数据。")
        return
    
    # 获取活动列表
    activities = data.get("activities", [])
    
    if activities:
        # 更新所有活动状态
        activities = update_activity_status(activities)
        data["activities"] = activities
        
        # 保存更新后的数据
        if save_data(data):
            print(f"已更新 {len(activities)} 个活动的状态。")
        else:
            print("活动状态更新保存失败。")
    else:
        print("暂无活动数据。")
    
    print("系统初始化完成。")
    print()


def main():
    """程序主入口"""
    # 系统初始化
    initialize_system()
    
    # 启动交互界面
    run()


if __name__ == "__main__":
    main()
