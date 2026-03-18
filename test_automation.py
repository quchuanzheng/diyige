"""
自动化测试脚本 - 验证活动报名截止时间管理与筛选功能
"""

import os
import json
from datetime import datetime, timedelta

# 导入各模块函数
from data_manage import (
    load_data, save_data, init_data,
    add_user, find_user,
    add_activity, edit_activity, find_activity, get_all_activities,
    check_deadline_format, update_activity_status,
    update_activity_participants
)
from activity_core import (
    add_new_activity, edit_exist_activity, set_activity_deadline,
    get_activity_deadline, filter_activities,
    apply_for_activity, get_activity_detail
)
from user_core import (
    register_user, login_user, check_user_apply
)

# 测试数据文件
TEST_DATA_FILE = "test_club_data.json"


def setup_test_data():
    """设置测试数据"""
    # 备份原始数据文件
    if os.path.exists("club_data.json"):
        os.rename("club_data.json", "club_data.json.backup")
    
    # 创建测试数据
    data = init_data()
    
    # 添加测试用户
    data["users"] = [
        {"username": "admin", "password": "admin123", "role": "admin", "joined_activities": []},
        {"username": "student1", "password": "stu123", "role": "student", "joined_activities": []},
        {"username": "student2", "password": "stu123", "role": "student", "joined_activities": []}
    ]
    
    # 添加测试活动（包含历史数据格式，无deadline字段）
    future_time = datetime.now() + timedelta(days=7)
    past_time = datetime.now() - timedelta(days=1)
    
    data["activities"] = [
        {
            "id": 1,
            "name": "历史活动（无截止时间）",
            "description": "测试历史数据兼容",
            "event_time": future_time.strftime("%Y-%m-%d %H:%M"),
            "location": "操场",
            "max_participants": 10,
            "current_participants": 0,
            "participants": [],
            "creator": "admin"
            # 注意：没有deadline和status字段，测试自动初始化
        },
        {
            "id": 2,
            "name": "即将截止的活动",
            "description": "测试截止功能",
            "event_time": (future_time + timedelta(days=1)).strftime("%Y-%m-%d %H:%M"),
            "deadline": (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"),
            "location": "教室A",
            "max_participants": 5,
            "current_participants": 0,
            "participants": [],
            "creator": "admin"
        },
        {
            "id": 3,
            "name": "已截止的活动",
            "description": "测试已截止状态",
            "event_time": (future_time + timedelta(days=2)).strftime("%Y-%m-%d %H:%M"),
            "deadline": past_time.strftime("%Y-%m-%d %H:%M"),
            "location": "图书馆",
            "max_participants": 3,
            "current_participants": 0,
            "participants": [],
            "creator": "admin"
        },
        {
            "id": 4,
            "name": "人数已满的活动",
            "description": "测试满员状态",
            "event_time": (future_time + timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
            "deadline": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d %H:%M"),
            "location": "会议室",
            "max_participants": 2,
            "current_participants": 2,
            "participants": ["student1", "student2"],
            "creator": "admin"
        }
    ]
    
    with open("club_data.json", 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print("✓ 测试数据已创建")


def cleanup_test_data():
    """清理测试数据"""
    if os.path.exists("club_data.json"):
        os.remove("club_data.json")
    
    # 恢复原始数据
    if os.path.exists("club_data.json.backup"):
        os.rename("club_data.json.backup", "club_data.json")
    
    print("✓ 测试数据已清理")


def test_deadline_format_check():
    """测试截止时间格式校验"""
    print("\n【测试】截止时间格式校验")
    
    # 正确格式
    assert check_deadline_format("2024-12-31 18:00") == True, "正确格式应通过"
    assert check_deadline_format("2024-01-01 00:00") == True, "边界时间应通过"
    
    # 错误格式
    assert check_deadline_format("2024/12/31 18:00") == False, "斜杠格式应失败"
    assert check_deadline_format("2024-12-31") == False, "缺少时间应失败"
    assert check_deadline_format("18:00") == False, "缺少日期应失败"
    assert check_deadline_format("") == False, "空字符串应失败"
    assert check_deadline_format(None) == False, "None应失败"
    
    print("✓ 截止时间格式校验测试通过")


def test_activity_status_update():
    """测试活动状态自动更新"""
    print("\n【测试】活动状态自动更新")
    
    # 加载测试数据
    data, _ = load_data()
    activities = data.get("activities", [])
    
    # 更新状态
    updated = update_activity_status(activities)
    
    # 验证历史数据被初始化
    activity1 = next((a for a in updated if a["id"] == 1), None)
    assert activity1 is not None, "活动1应存在"
    assert "deadline" in activity1, "历史活动应被添加deadline字段"
    assert "status" in activity1, "历史活动应被添加status字段"
    
    # 验证即将截止的活动状态
    activity2 = next((a for a in updated if a["id"] == 2), None)
    assert activity2["status"] in ["未截止/未满", "未截止/已满"], "未截止活动状态应正确"
    
    # 验证已截止的活动状态
    activity3 = next((a for a in updated if a["id"] == 3), None)
    assert activity3["status"] == "已截止", "已过截止时间应显示已截止"
    
    # 验证人数已满的活动状态
    activity4 = next((a for a in updated if a["id"] == 4), None)
    assert activity4["status"] == "未截止/已满", "人数满但未截止应显示未截止/已满"
    
    print("✓ 活动状态自动更新测试通过")


def test_add_activity_with_deadline():
    """测试添加带截止时间的活动"""
    print("\n【测试】添加带截止时间的活动")
    
    future_time = datetime.now() + timedelta(days=10)
    deadline = datetime.now() + timedelta(days=5)
    
    # 正常添加
    success, msg = add_new_activity(
        name="新测试活动",
        description="测试添加功能",
        event_time=future_time.strftime("%Y-%m-%d %H:%M"),
        location="实验室",
        max_participants=20,
        deadline=deadline.strftime("%Y-%m-%d %H:%M"),
        creator="admin"
    )
    assert success, f"添加活动应成功: {msg}"
    
    # 验证截止时间格式错误
    success, msg = add_new_activity(
        name="错误活动",
        description="测试错误格式",
        event_time=future_time.strftime("%Y-%m-%d %H:%M"),
        location="实验室",
        max_participants=10,
        deadline="2024/12/31 18:00",  # 错误格式
        creator="admin"
    )
    assert not success, "错误格式应失败"
    assert "格式错误" in msg, "应提示格式错误"
    
    # 验证截止时间早于当前时间
    past_deadline = datetime.now() - timedelta(days=1)
    success, msg = add_new_activity(
        name="错误活动2",
        description="测试过去时间",
        event_time=future_time.strftime("%Y-%m-%d %H:%M"),
        location="实验室",
        max_participants=10,
        deadline=past_deadline.strftime("%Y-%m-%d %H:%M"),
        creator="admin"
    )
    assert not success, "过去时间应失败"
    assert "不能早于当前时间" in msg, "应提示时间错误"
    
    # 验证截止时间晚于举办时间
    late_deadline = future_time + timedelta(days=1)
    success, msg = add_new_activity(
        name="错误活动3",
        description="测试晚于举办时间",
        event_time=future_time.strftime("%Y-%m-%d %H:%M"),
        location="实验室",
        max_participants=10,
        deadline=late_deadline.strftime("%Y-%m-%d %H:%M"),
        creator="admin"
    )
    assert not success, "晚于举办时间应失败"
    assert "不能晚于举办时间" in msg, "应提示时间错误"
    
    print("✓ 添加带截止时间的活动测试通过")


def test_set_activity_deadline():
    """测试设置活动截止时间"""
    print("\n【测试】设置活动截止时间")
    
    future_time = datetime.now() + timedelta(days=5)
    
    # 正常设置
    success, msg = set_activity_deadline(1, future_time.strftime("%Y-%m-%d %H:%M"))
    assert success, f"设置截止时间应成功: {msg}"
    
    # 验证设置成功
    deadline, found = get_activity_deadline(1)
    assert found, "应能找到活动"
    assert deadline == future_time.strftime("%Y-%m-%d %H:%M"), "截止时间应正确"
    
    # 设置不存在的活动
    success, msg = set_activity_deadline(999, future_time.strftime("%Y-%m-%d %H:%M"))
    assert not success, "不存在的活动应失败"
    
    print("✓ 设置活动截止时间测试通过")


def test_filter_activities():
    """测试活动筛选功能"""
    print("\n【测试】活动筛选功能")
    
    # 按状态筛选
    activities, success = filter_activities({"status": "已截止"})
    assert success, "筛选应成功"
    assert all(a["status"] == "已截止" for a in activities), "应只返回已截止活动"
    
    # 按报名情况筛选
    activities, success = filter_activities({"enrollment": "已满"})
    assert success, "筛选应成功"
    assert all(a["current_participants"] >= a["max_participants"] for a in activities), "应只返回已满活动"
    
    # 按时间排序
    activities, success = filter_activities({"time_order": "asc"})
    assert success, "排序应成功"
    if len(activities) >= 2:
        for i in range(len(activities) - 1):
            t1 = datetime.strptime(activities[i]["event_time"], "%Y-%m-%d %H:%M")
            t2 = datetime.strptime(activities[i+1]["event_time"], "%Y-%m-%d %H:%M")
            assert t1 <= t2, "应按时间正序排列"
    
    # 组合筛选
    activities, success = filter_activities({
        "status_list": ["未截止/未满", "未截止/已满"],
        "time_order": "desc"
    })
    assert success, "组合筛选应成功"
    assert all(a["status"] in ["未截止/未满", "未截止/已满"] for a in activities), "应只返回未截止活动"
    
    print("✓ 活动筛选功能测试通过")


def test_apply_with_deadline():
    """测试截止后报名"""
    print("\n【测试】截止后报名限制")
    
    # 尝试报名已截止的活动（活动3）
    success, msg = apply_for_activity(3, "student1")
    assert not success, "已截止活动应报名失败"
    assert "已过报名截止时间" in msg, "应提示截止时间错误"
    
    # 尝试报名未截止的活动（活动2）
    success, msg = apply_for_activity(2, "student1")
    assert success, f"未截止活动应报名成功: {msg}"
    
    # 重复报名检查
    success, msg = apply_for_activity(2, "student1")
    assert not success, "重复报名应失败"
    
    print("✓ 截止后报名限制测试通过")


def test_check_user_apply():
    """测试用户报名检查"""
    print("\n【测试】用户报名检查")
    
    # 检查已截止活动
    can_apply, msg = check_user_apply("student2", 3)
    assert not can_apply, "已截止活动应不能报名"
    assert "已过报名截止时间" in msg, "应提示截止时间错误"
    
    # 检查可报名活动
    can_apply, msg = check_user_apply("student2", 2)
    # 注意：student2可能已经报名了活动2，所以可能返回已报名
    # 但至少不应返回截止时间错误
    assert "已过报名截止时间" not in msg, "未截止活动不应提示截止时间错误"
    
    print("✓ 用户报名检查测试通过")


def test_edit_activity_event_time():
    """测试编辑活动举办时间的兼容性"""
    print("\n【测试】编辑活动举办时间兼容性")
    
    # 获取活动1的当前信息
    activity, found = get_activity_detail(1)
    assert found, "活动应存在"
    
    current_deadline = activity.get("deadline", "")
    
    # 尝试设置早于截止时间的举办时间
    if current_deadline:
        deadline_dt = datetime.strptime(current_deadline, "%Y-%m-%d %H:%M")
        new_event_time = (deadline_dt - timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        
        success, msg = edit_exist_activity(1, {"event_time": new_event_time})
        # 应该失败，因为举办时间不能早于截止时间
        assert not success or "不能早于截止时间" in msg, "应提示时间冲突"
    
    print("✓ 编辑活动举办时间兼容性测试通过")


def test_data_persistence():
    """测试数据持久化"""
    print("\n【测试】数据持久化")
    
    # 添加新活动
    future_time = datetime.now() + timedelta(days=15)
    deadline = datetime.now() + timedelta(days=10)
    
    success, msg = add_new_activity(
        name="持久化测试活动",
        description="测试数据持久化",
        event_time=future_time.strftime("%Y-%m-%d %H:%M"),
        location="测试地点",
        max_participants=30,
        deadline=deadline.strftime("%Y-%m-%d %H:%M"),
        creator="admin"
    )
    assert success, f"添加活动应成功: {msg}"
    
    # 重新加载数据
    activities, success = get_all_activities()
    assert success, "加载数据应成功"
    
    # 验证新活动存在
    new_activity = next((a for a in activities if a["name"] == "持久化测试活动"), None)
    assert new_activity is not None, "新活动应在数据中"
    assert new_activity.get("deadline") == deadline.strftime("%Y-%m-%d %H:%M"), "截止时间应正确保存"
    
    print("✓ 数据持久化测试通过")


def run_all_tests():
    """运行所有测试"""
    print("=" * 50)
    print("开始自动化测试")
    print("=" * 50)
    
    try:
        # 设置测试数据
        setup_test_data()
        
        # 运行测试
        test_deadline_format_check()
        test_activity_status_update()
        test_add_activity_with_deadline()
        test_set_activity_deadline()
        test_filter_activities()
        test_apply_with_deadline()
        test_check_user_apply()
        test_edit_activity_event_time()
        test_data_persistence()
        
        print("\n" + "=" * 50)
        print("✓ 所有测试通过！")
        print("=" * 50)
        
    except AssertionError as e:
        print(f"\n✗ 测试失败: {e}")
        raise
    except Exception as e:
        print(f"\n✗ 测试出错: {e}")
        raise
    finally:
        # 清理测试数据
        cleanup_test_data()


if __name__ == "__main__":
    run_all_tests()
