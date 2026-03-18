"""
用户业务层 - 负责用户相关的业务逻辑处理
"""

from data_manage import add_user, find_user, update_user_activities, get_all_activities
from activity_core import get_activity_detail, filter_activities


def register_user(username, password, role="student"):
    """
    用户注册
    参数:
        username - 用户名
        password - 密码
        role - 角色（admin/student）
    返回: (是否成功, 提示信息)
    """
    # 校验用户名
    if not username or len(username) < 3:
        return False, "用户名长度至少3个字符"
    
    # 校验密码
    if not password or len(password) < 6:
        return False, "密码长度至少6个字符"
    
    # 检查用户名是否已存在
    _, found = find_user(username)
    if found:
        return False, "用户名已存在"
    
    user_info = {
        "username": username,
        "password": password,
        "role": role,
        "joined_activities": []
    }
    
    return add_user(user_info)


def login_user(username, password):
    """
    用户登录
    参数:
        username - 用户名
        password - 密码
    返回: (用户信息字典, 是否成功, 提示信息)
    """
    user, found = find_user(username)
    
    if not found:
        return None, False, "用户名不存在"
    
    if user.get("password") != password:
        return None, False, "密码错误"
    
    return user, True, "登录成功"


def check_user_role(username):
    """
    检查用户角色
    参数: username - 用户名
    返回: (角色字符串, 是否成功)
    """
    user, found = find_user(username)
    if not found:
        return None, False
    
    return user.get("role", "student"), True


def check_user_apply(username, activity_id):
    """
    检查用户是否可以报名活动
    参数:
        username - 用户名
        activity_id - 活动ID
    返回: (是否可报名, 提示信息)
    """
    # 检查用户是否存在
    user, found = find_user(username)
    if not found:
        return False, "用户不存在"
    
    # 检查活动是否存在
    activity, found = get_activity_detail(activity_id)
    if not found:
        return False, "活动不存在"
    
    # 检查是否已报名
    joined_activities = user.get("joined_activities", [])
    if activity_id in joined_activities:
        return False, "已报名该活动"
    
    # 检查活动是否已截止 - 调用activity_core的状态查询方法
    activities, success = filter_activities({"status": "已截止"})
    if success:
        for a in activities:
            if a.get("id") == activity_id:
                return False, "该活动已过报名截止时间，无法报名"
    
    # 检查人数是否已满
    if activity.get("current_participants", 0) >= activity.get("max_participants", 0):
        return False, "活动人数已满"
    
    return True, "可以报名"


def join_activity(username, activity_id):
    """
    用户报名活动
    参数:
        username - 用户名
        activity_id - 活动ID
    返回: (是否成功, 提示信息)
    """
    # 检查是否可以报名
    can_apply, msg = check_user_apply(username, activity_id)
    if not can_apply:
        return False, msg
    
    # 更新用户参与列表
    success, msg = update_user_activities(username, activity_id, "add")
    if not success:
        return False, msg
    
    return True, "报名成功"


def quit_activity(username, activity_id):
    """
    用户取消报名
    参数:
        username - 用户名
        activity_id - 活动ID
    返回: (是否成功, 提示信息)
    """
    # 检查用户是否存在
    user, found = find_user(username)
    if not found:
        return False, "用户不存在"
    
    # 检查是否已报名
    joined_activities = user.get("joined_activities", [])
    if activity_id not in joined_activities:
        return False, "未报名该活动"
    
    # 更新用户参与列表
    return update_user_activities(username, activity_id, "remove")


def get_user_info(username):
    """
    获取用户信息
    参数: username - 用户名
    返回: (用户信息字典, 是否成功)
    """
    return find_user(username)


def update_user_password(username, old_password, new_password):
    """
    修改用户密码
    参数:
        username - 用户名
        old_password - 旧密码
        new_password - 新密码
    返回: (是否成功, 提示信息)
    """
    user, found = find_user(username)
    if not found:
        return False, "用户不存在"
    
    if user.get("password") != old_password:
        return False, "旧密码错误"
    
    if len(new_password) < 6:
        return False, "新密码长度至少6个字符"
    
    from data_manage import load_data, save_data
    data, success = load_data()
    if not success:
        return False, "数据加载失败"
    
    for i, u in enumerate(data.get("users", [])):
        if u.get("username") == username:
            data["users"][i]["password"] = new_password
            if save_data(data):
                return True, "密码修改成功"
            return False, "数据保存失败"
    
    return False, "用户不存在"
