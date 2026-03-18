"""
活动业务层 - 负责活动相关的业务逻辑处理
"""

from datetime import datetime
from data_manage import (
    add_activity,
    edit_activity,
    delete_activity,
    find_activity,
    get_all_activities,
    update_activity_participants,
    check_deadline_format,
    update_activity_status
)


def add_new_activity(name, description, event_time, location, max_participants, deadline, creator):
    """
    添加新活动
    参数:
        name - 活动名称
        description - 活动描述
        event_time - 举办时间 (YYYY-MM-DD HH:MM)
        location - 活动地点
        max_participants - 最大参与人数
        deadline - 报名截止时间 (YYYY-MM-DD HH:MM)
        creator - 创建者用户名
    返回: (是否成功, 提示信息)
    """
    # 校验截止时间格式
    if not check_deadline_format(deadline):
        return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    
    # 校验举办时间格式
    try:
        event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
    except ValueError:
        return False, "举办时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    
    # 校验截止时间不能早于当前时间
    now = datetime.now()
    deadline_dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
    if deadline_dt < now:
        return False, "截止时间不能早于当前时间"
    
    # 校验截止时间不能晚于举办时间
    if deadline_dt > event_dt:
        return False, "截止时间不能晚于举办时间"
    
    # 校验最大参与人数
    try:
        max_num = int(max_participants)
        if max_num <= 0:
            return False, "最大参与人数必须大于0"
    except (ValueError, TypeError):
        return False, "最大参与人数必须是正整数"
    
    activity_info = {
        "name": name,
        "description": description,
        "event_time": event_time,
        "location": location,
        "max_participants": max_num,
        "deadline": deadline,
        "creator": creator
    }
    
    return add_activity(activity_info)


def edit_exist_activity(activity_id, updated_fields):
    """
    编辑现有活动
    参数:
        activity_id - 活动ID
        updated_fields - 要更新的字段字典
    返回: (是否成功, 提示信息)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return False, "活动ID必须是整数"
    
    # 检查活动是否存在
    activity, found = find_activity(activity_id)
    if not found:
        return False, "活动不存在"
    
    # 如果更新了截止时间，需要校验
    if "deadline" in updated_fields:
        new_deadline = updated_fields["deadline"]
        if not check_deadline_format(new_deadline):
            return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
        
        deadline_dt = datetime.strptime(new_deadline, "%Y-%m-%d %H:%M")
        now = datetime.now()
        
        # 截止时间不能早于当前时间（除非是已存在的活动且已截止）
        if deadline_dt < now and activity.get("status") != "已截止":
            return False, "截止时间不能早于当前时间"
        
        # 如果更新了举办时间，需要校验截止时间不能晚于举办时间
        event_time = updated_fields.get("event_time", activity.get("event_time", ""))
        try:
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            if deadline_dt > event_dt:
                return False, "截止时间不能晚于举办时间"
        except ValueError:
            return False, "举办时间格式错误"
    
    # 如果更新了举办时间，需要校验与现有截止时间的兼容性
    if "event_time" in updated_fields and "deadline" not in updated_fields:
        try:
            event_dt = datetime.strptime(updated_fields["event_time"], "%Y-%m-%d %H:%M")
            current_deadline = activity.get("deadline", "")
            if current_deadline:
                deadline_dt = datetime.strptime(current_deadline, "%Y-%m-%d %H:%M")
                if deadline_dt > event_dt:
                    return False, "举办时间不能早于截止时间，请先修改截止时间"
        except ValueError:
            return False, "举办时间格式错误"
    
    return edit_activity(activity_id, updated_fields)


def set_activity_deadline(activity_id, new_deadline):
    """
    设置活动报名截止时间
    参数:
        activity_id - 活动ID
        new_deadline - 新截止时间 (YYYY-MM-DD HH:MM)
    返回: (是否成功, 提示信息)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return False, "活动ID必须是整数"
    
    # 校验截止时间格式
    if not check_deadline_format(new_deadline):
        return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    
    # 检查活动是否存在
    activity, found = find_activity(activity_id)
    if not found:
        return False, "活动不存在"
    
    deadline_dt = datetime.strptime(new_deadline, "%Y-%m-%d %H:%M")
    now = datetime.now()
    
    # 截止时间不能早于当前时间（除非是已截止的活动）
    if deadline_dt < now and activity.get("status") != "已截止":
        return False, "截止时间不能早于当前时间"
    
    # 截止时间不能晚于举办时间
    event_time = activity.get("event_time", "")
    try:
        event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
        if deadline_dt > event_dt:
            return False, "截止时间不能晚于举办时间"
    except ValueError:
        return False, "举办时间格式错误"
    
    # 更新截止时间
    success, msg = edit_activity(activity_id, {"deadline": new_deadline})
    if success:
        return True, "截止时间设置成功"
    return False, msg


def get_activity_deadline(activity_id):
    """
    获取活动报名截止时间
    参数: activity_id - 活动ID
    返回: (截止时间字符串, 是否成功)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return None, False
    
    activity, found = find_activity(activity_id)
    if not found:
        return None, False
    
    return activity.get("deadline", ""), True


def filter_activities(filter_cond):
    """
    根据条件筛选活动
    参数:
        filter_cond - 筛选条件字典，支持:
            - status: 活动状态（"未截止/未满", "未截止/已满", "已截止"）
            - enrollment: 报名情况（"未满", "已满"）
            - time_order: 时间排序（"asc"正序, "desc"倒序）
            - status_list: 状态列表（用于组合筛选）
    返回: (筛选后的活动列表, 是否成功)
    """
    activities, success = get_all_activities()
    if not success:
        return [], False
    
    # 更新所有活动状态
    activities = update_activity_status(activities)
    
    result = activities[:]
    
    # 按状态筛选
    if "status" in filter_cond:
        target_status = filter_cond["status"]
        result = [a for a in result if a.get("status") == target_status]
    
    # 按报名情况筛选（未满/已满）
    if "enrollment" in filter_cond:
        enrollment = filter_cond["enrollment"]
        if enrollment == "未满":
            result = [a for a in result if a.get("current_participants", 0) < a.get("max_participants", 0)]
        elif enrollment == "已满":
            result = [a for a in result if a.get("current_participants", 0) >= a.get("max_participants", 0)]
    
    # 按状态列表筛选（组合筛选）
    if "status_list" in filter_cond:
        status_list = filter_cond["status_list"]
        result = [a for a in result if a.get("status") in status_list]
    
    # 按举办时间排序
    if "time_order" in filter_cond:
        order = filter_cond["time_order"]
        try:
            result.sort(key=lambda x: datetime.strptime(x.get("event_time", "1970-01-01 00:00"), "%Y-%m-%d %H:%M"))
            if order == "desc":
                result.reverse()
        except (ValueError, TypeError):
            pass  # 排序失败则保持原顺序
    
    return result, True


def delete_exist_activity(activity_id):
    """
    删除活动
    参数: activity_id - 活动ID
    返回: (是否成功, 提示信息)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return False, "活动ID必须是整数"
    
    return delete_activity(activity_id)


def get_activity_detail(activity_id):
    """
    获取活动详情
    参数: activity_id - 活动ID
    返回: (活动信息字典, 是否成功)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return None, False
    
    activity, found = find_activity(activity_id)
    if not found:
        return None, False
    
    return activity, True


def apply_for_activity(activity_id, username):
    """
    报名参加活动
    参数:
        activity_id - 活动ID
        username - 报名用户
    返回: (是否成功, 提示信息)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return False, "活动ID必须是整数"
    
    # 检查活动是否存在
    activity, found = find_activity(activity_id)
    if not found:
        return False, "活动不存在"
    
    # 检查活动是否已截止
    activities, _ = get_all_activities()
    activities = update_activity_status(activities)
    for a in activities:
        if a.get("id") == activity_id:
            if a.get("status") == "已截止":
                return False, "该活动已过报名截止时间，无法报名"
            break
    
    # 检查人数是否已满
    if activity.get("current_participants", 0) >= activity.get("max_participants", 0):
        return False, "活动人数已满"
    
    return update_activity_participants(activity_id, username, "add")


def cancel_activity_registration(activity_id, username):
    """
    取消活动报名
    参数:
        activity_id - 活动ID
        username - 用户
    返回: (是否成功, 提示信息)
    """
    try:
        activity_id = int(activity_id)
    except (ValueError, TypeError):
        return False, "活动ID必须是整数"
    
    return update_activity_participants(activity_id, username, "remove")


def get_user_joined_activities(username):
    """
    获取用户已报名的活动列表
    参数: username - 用户名
    返回: (活动列表, 是否成功)
    """
    activities, success = get_all_activities()
    if not success:
        return [], False
    
    # 更新状态
    activities = update_activity_status(activities)
    
    result = []
    for activity in activities:
        if username in activity.get("participants", []):
            result.append(activity)
    
    return result, True


def get_available_activities(username):
    """
    获取用户可报名的活动列表（未报名且未截止且未满）
    参数: username - 用户名
    返回: (活动列表, 是否成功)
    """
    activities, success = get_all_activities()
    if not success:
        return [], False
    
    # 更新状态
    activities = update_activity_status(activities)
    
    result = []
    for activity in activities:
        # 未报名且状态为未截止/未满
        if username not in activity.get("participants", []) and activity.get("status") == "未截止/未满":
            result.append(activity)
    
    return result, True
