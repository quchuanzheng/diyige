"""
数据管理层 - 负责所有数据持久化和基础数据操作
"""

import json
import os
from datetime import datetime, timedelta

# 数据文件路径
DATA_FILE = "club_data.json"


def load_data():
    """
    加载数据文件
    返回: (数据字典, 是否成功)
    """
    if not os.path.exists(DATA_FILE):
        return init_data(), True
    
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data, True
    except Exception as e:
        print(f"数据加载失败: {e}")
        return init_data(), False


def save_data(data):
    """
    保存数据到文件
    返回: 是否成功
    """
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"数据保存失败: {e}")
        return False


def init_data():
    """
    初始化数据结构
    返回: 初始数据字典
    """
    return {
        "users": [],
        "activities": []
    }


def get_all_users():
    """
    获取所有用户列表
    返回: (用户列表, 是否成功)
    """
    data, success = load_data()
    if not success:
        return [], False
    return data.get("users", []), True


def get_all_activities():
    """
    获取所有活动列表
    返回: (活动列表, 是否成功)
    """
    data, success = load_data()
    if not success:
        return [], False
    return data.get("activities", []), True


def add_user(user_info):
    """
    添加新用户
    参数: user_info - 用户信息字典
    返回: (是否成功, 提示信息)
    """
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    # 检查用户名是否已存在
    for user in data.get("users", []):
        if user.get("username") == user_info.get("username"):
            return False, "用户名已存在"
    
    data["users"].append(user_info)
    if save_data(data):
        return True, "用户注册成功"
    return False, "数据保存失败"


def find_user(username):
    """
    根据用户名查找用户
    参数: username - 用户名
    返回: (用户信息字典, 是否找到)
    """
    users, success = get_all_users()
    if not success:
        return None, False
    
    for user in users:
        if user.get("username") == username:
            return user, True
    return None, False


def check_deadline_format(deadline):
    """
    校验截止时间格式是否为 YYYY-MM-DD HH:MM
    参数: deadline - 截止时间字符串
    返回: 布尔值，格式正确返回True
    """
    if not deadline or not isinstance(deadline, str):
        return False
    
    try:
        datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        return True
    except ValueError:
        return False


def update_activity_status(activity_list):
    """
    遍历活动列表，根据「截止时间」「报名人数上限」自动更新 status
    状态枚举：未截止/未满、未截止/已满、已截止
    参数: activity_list - 活动列表
    返回: 更新后的活动列表
    """
    now = datetime.now()
    
    for activity in activity_list:
        # 确保活动有 deadline 字段
        if "deadline" not in activity or not activity["deadline"]:
            # 默认赋值：举办时间+1天
            event_time_str = activity.get("event_time", "")
            try:
                event_time = datetime.strptime(event_time_str, "%Y-%m-%d %H:%M")
                deadline = event_time + timedelta(days=1)
                activity["deadline"] = deadline.strftime("Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                # 如果举办时间格式错误，使用当前时间+1天
                deadline = now + timedelta(days=1)
                activity["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
        
        # 确保活动有 status 字段
        if "status" not in activity:
            activity["status"] = ""
        
        # 解析截止时间
        try:
            deadline = datetime.strptime(activity["deadline"], "%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            # 格式错误，标记为已截止
            activity["status"] = "已截止"
            continue
        
        # 检查是否已截止
        if now > deadline:
            activity["status"] = "已截止"
        else:
            # 未截止，检查报名人数
            current = activity.get("current_participants", 0)
            max_limit = activity.get("max_participants", 0)
            if current >= max_limit:
                activity["status"] = "未截止/已满"
            else:
                activity["status"] = "未截止/未满"
    
    return activity_list


def add_activity(activity_info):
    """
    添加新活动
    参数: activity_info - 活动信息字典，包含 deadline 字段
    返回: (是否成功, 提示信息)
    """
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    # 确保有 activities 列表
    if "activities" not in data:
        data["activities"] = []
    
    # 生成活动ID
    activity_id = len(data["activities"]) + 1
    activity_info["id"] = activity_id
    
    # 初始化报名人数
    if "current_participants" not in activity_info:
        activity_info["current_participants"] = 0
    
    # 初始化报名列表
    if "participants" not in activity_info:
        activity_info["participants"] = []
    
    # 确保有 deadline 字段
    if "deadline" not in activity_info or not activity_info["deadline"]:
        event_time_str = activity_info.get("event_time", "")
        try:
            event_time = datetime.strptime(event_time_str, "%Y-%m-%d %H:%M")
            deadline = event_time + timedelta(days=1)
            activity_info["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            deadline = datetime.now() + timedelta(days=1)
            activity_info["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
    
    # 初始化状态
    activity_info["status"] = ""
    
    data["activities"].append(activity_info)
    
    # 更新状态
    data["activities"] = update_activity_status(data["activities"])
    
    if save_data(data):
        return True, "活动添加成功"
    return False, "数据保存失败"


def edit_activity(activity_id, updated_info):
    """
    编辑活动信息
    参数: activity_id - 活动ID, updated_info - 更新的信息字典
    返回: (是否成功, 提示信息)
    """
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    activities = data.get("activities", [])
    
    for i, activity in enumerate(activities):
        if activity.get("id") == activity_id:
            # 更新字段
            for key, value in updated_info.items():
                if key != "id":  # 不允许修改ID
                    activities[i][key] = value
            
            # 更新状态
            activities = update_activity_status(activities)
            data["activities"] = activities
            
            if save_data(data):
                return True, "活动更新成功"
            return False, "数据保存失败"
    
    return False, "活动不存在"


def delete_activity(activity_id):
    """
    删除活动
    参数: activity_id - 活动ID
    返回: (是否成功, 提示信息)
    """
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    activities = data.get("activities", [])
    
    for i, activity in enumerate(activities):
        if activity.get("id") == activity_id:
            activities.pop(i)
            data["activities"] = activities
            
            if save_data(data):
                return True, "活动删除成功"
            return False, "数据保存失败"
    
    return False, "活动不存在"


def find_activity(activity_id):
    """
    根据ID查找活动
    参数: activity_id - 活动ID
    返回: (活动信息字典, 是否找到)
    """
    activities, success = get_all_activities()
    if not success:
        return None, False
    
    for activity in activities:
        if activity.get("id") == activity_id:
            return activity, True
    return None, False


def update_activity_participants(activity_id, username, action="add"):
    """
    更新活动参与人员
    参数: activity_id - 活动ID, username - 用户名, action - "add"或"remove"
    返回: (是否成功, 提示信息)
    """
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    activities = data.get("activities", [])
    
    for i, activity in enumerate(activities):
        if activity.get("id") == activity_id:
            participants = activity.get("participants", [])
            current = activity.get("current_participants", 0)
            max_limit = activity.get("max_participants", 0)
            
            if action == "add":
                if username in participants:
                    return False, "已报名该活动"
                if current >= max_limit:
                    return False, "活动人数已满"
                
                participants.append(username)
                activities[i]["participants"] = participants
                activities[i]["current_participants"] = current + 1
                
            elif action == "remove":
                if username not in participants:
                    return False, "未报名该活动"
                
                participants.remove(username)
                activities[i]["participants"] = participants
                activities[i]["current_participants"] = max(0, current - 1)
            
            # 更新状态
            activities = update_activity_status(activities)
            data["activities"] = activities
            
            if save_data(data):
                return True, "操作成功"
            return False, "数据保存失败"
    
    return False, "活动不存在"


def update_user_activities(username, activity_id, action="add"):
    """
    更新用户参与的活动列表
    参数: username - 用户名, activity_id - 活动ID, action - "add"或"remove"
    返回: (是否成功, 提示信息)
    """
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    users = data.get("users", [])
    
    for i, user in enumerate(users):
        if user.get("username") == username:
            joined_activities = user.get("joined_activities", [])
            
            if action == "add":
                if activity_id in joined_activities:
                    return False, "已报名该活动"
                joined_activities.append(activity_id)
                
            elif action == "remove":
                if activity_id not in joined_activities:
                    return False, "未报名该活动"
                joined_activities.remove(activity_id)
            
            users[i]["joined_activities"] = joined_activities
            data["users"] = users
            
            if save_data(data):
                return True, "操作成功"
            return False, "数据保存失败"
    
    return False, "用户不存在"
