"""
交互层 - 负责控制台界面和用户交互
"""

from user_core import (
    register_user,
    login_user,
    check_user_role,
    join_activity,
    quit_activity,
    get_user_info,
    update_user_password
)
from activity_core import (
    add_new_activity,
    edit_exist_activity,
    delete_exist_activity,
    get_activity_detail,
    apply_for_activity,
    cancel_activity_registration,
    get_user_joined_activities,
    get_available_activities,
    filter_activities,
    set_activity_deadline
)
from data_manage import check_deadline_format


def print_header(title):
    """打印标题头"""
    print("\n" + "=" * 50)
    print(f"  {title}")
    print("=" * 50)


def print_separator():
    """打印分隔线"""
    print("-" * 50)


def get_input(prompt, allow_empty=False):
    """
    获取用户输入
    参数:
        prompt - 提示文本
        allow_empty - 是否允许空输入
    返回: 用户输入字符串
    """
    while True:
        user_input = input(prompt).strip()
        if not user_input and not allow_empty:
            print("输入不能为空，请重新输入。")
            continue
        return user_input


def get_int_input(prompt):
    """
    获取整数输入
    参数: prompt - 提示文本
    返回: 整数或None
    """
    while True:
        user_input = input(prompt).strip()
        if not user_input:
            print("输入不能为空，请重新输入。")
            continue
        try:
            return int(user_input)
        except ValueError:
            print("请输入有效的数字。")


def confirm_action(prompt):
    """
    确认操作
    参数: prompt - 提示文本
    返回: 是否确认
    """
    while True:
        choice = input(f"{prompt} (y/n): ").strip().lower()
        if choice in ['y', 'yes', '是']:
            return True
        elif choice in ['n', 'no', '否']:
            return False
        print("请输入 y 或 n。")


def show_main_menu():
    """显示主菜单"""
    print_header("校园社团活动管理系统")
    print("  1. 用户登录")
    print("  2. 用户注册")
    print("  0. 退出系统")
    print_separator()


def show_admin_menu():
    """显示管理员菜单"""
    print_header("管理员菜单")
    print("  1. 添加活动")
    print("  2. 编辑活动")
    print("  3. 删除活动")
    print("  4. 查看所有活动")
    print("  5. 按条件筛选活动")
    print("  6. 查看活动详情")
    print("  7. 修改密码")
    print("  0. 退出登录")
    print_separator()


def show_student_menu():
    """显示学生菜单"""
    print_header("学生菜单")
    print("  1. 按条件筛选活动")
    print("  2. 查看我报名的活动")
    print("  3. 报名活动")
    print("  4. 取消报名")
    print("  5. 查看活动详情")
    print("  6. 修改密码")
    print("  0. 退出登录")
    print_separator()


def show_edit_menu():
    """显示活动编辑菜单"""
    print_header("编辑活动")
    print("  1. 修改活动名称")
    print("  2. 修改活动描述")
    print("  3. 修改举办时间")
    print("  4. 修改活动地点")
    print("  5. 修改人数上限")
    print("  6. 修改报名截止时间")
    print("  0. 返回上级菜单")
    print_separator()


def show_filter_menu():
    """显示筛选菜单"""
    print_header("筛选活动")
    print("  1. 按状态筛选")
    print("  2. 按报名情况筛选")
    print("  3. 按举办时间排序")
    print("  4. 组合筛选")
    print("  0. 返回上级菜单")
    print_separator()


def show_status_filter_menu():
    """显示状态筛选菜单"""
    print_header("按状态筛选")
    print("  1. 未截止/未满")
    print("  2. 未截止/已满")
    print("  3. 已截止")
    print("  0. 返回上级菜单")
    print_separator()


def show_enrollment_filter_menu():
    """显示报名情况筛选菜单"""
    print_header("按报名情况筛选")
    print("  1. 未满")
    print("  2. 已满")
    print("  0. 返回上级菜单")
    print_separator()


def show_time_order_menu():
    """显示时间排序菜单"""
    print_header("按举办时间排序")
    print("  1. 正序（从早到晚）")
    print("  2. 倒序（从晚到早）")
    print("  0. 返回上级菜单")
    print_separator()


def format_activity_row(activity, is_detail=False):
    """
    格式化活动信息为行字符串
    参数:
        activity - 活动字典
        is_detail - 是否显示详情
    返回: 格式化字符串
    """
    activity_id = activity.get("id", "N/A")
    name = activity.get("name", "未知")
    event_time = activity.get("event_time", "未知")
    location = activity.get("location", "未知")
    current = activity.get("current_participants", 0)
    max_p = activity.get("max_participants", 0)
    deadline = activity.get("deadline", "未设置")
    status = activity.get("status", "未知")
    
    if is_detail:
        description = activity.get("description", "无")
        creator = activity.get("creator", "未知")
        participants = activity.get("participants", [])
        
        result = f"""
活动ID: {activity_id}
活动名称: {name}
活动描述: {description}
举办时间: {event_time}
报名截止时间: {deadline}
活动状态: {status}
活动地点: {location}
参与人数: {current}/{max_p}
创建者: {creator}
已报名人员: {', '.join(participants) if participants else '无'}
"""
        return result
    else:
        # 列表展示，保持对齐
        name_display = name[:15] + "..." if len(name) > 15 else name
        return f"{activity_id:<5} {name_display:<18} {event_time:<18} {deadline:<18} {status:<12} {location:<12} {current}/{max_p}"


def show_activity_list(activities, title="活动列表"):
    """
    显示活动列表
    参数:
        activities - 活动列表
        title - 列表标题
    """
    print_header(title)
    
    if not activities:
        print("暂无活动数据。")
        return
    
    # 表头
    print(f"{'ID':<5} {'名称':<18} {'举办时间':<18} {'报名截止':<18} {'状态':<12} {'地点':<12} {'人数':<8}")
    print("-" * 95)
    
    for activity in activities:
        print(format_activity_row(activity))
    
    print_separator()
    print(f"共 {len(activities)} 条记录")


def show_activity_detail(activity_id):
    """
    显示活动详情
    参数: activity_id - 活动ID
    """
    activity, found = get_activity_detail(activity_id)
    
    if not found:
        print("活动不存在。")
        return
    
    print_header("活动详情")
    print(format_activity_row(activity, is_detail=True))


def handle_register():
    """处理用户注册"""
    print_header("用户注册")
    
    username = get_input("请输入用户名（至少3个字符）: ")
    password = get_input("请输入密码（至少6个字符）: ")
    confirm_password = get_input("请确认密码: ")
    
    if password != confirm_password:
        print("两次输入的密码不一致。")
        return None
    
    success, msg = register_user(username, password)
    print(msg)
    
    if success:
        return username
    return None


def handle_login():
    """处理用户登录"""
    print_header("用户登录")
    
    username = get_input("请输入用户名: ")
    password = get_input("请输入密码: ")
    
    user, success, msg = login_user(username, password)
    print(msg)
    
    if success:
        return user
    return None


def handle_add_activity(username):
    """处理添加活动"""
    print_header("添加活动")
    
    name = get_input("请输入活动名称: ")
    description = get_input("请输入活动描述: ")
    event_time = get_input("请输入举办时间 (YYYY-MM-DD HH:MM): ")
    location = get_input("请输入活动地点: ")
    max_participants = get_int_input("请输入最大参与人数: ")
    
    # 截止时间输入和校验
    while True:
        deadline = get_input("请输入报名截止时间 (YYYY-MM-DD HH:MM): ")
        if check_deadline_format(deadline):
            break
        print("时间格式错误，请使用 YYYY-MM-DD HH:MM 格式，例如 2024-12-31 18:00")
    
    success, msg = add_new_activity(
        name, description, event_time, location,
        max_participants, deadline, username
    )
    print(msg)


def handle_edit_activity():
    """处理编辑活动"""
    print_header("编辑活动")
    
    activity_id = get_int_input("请输入要编辑的活动ID: ")
    activity, found = get_activity_detail(activity_id)
    
    if not found:
        print("活动不存在。")
        return
    
    while True:
        show_edit_menu()
        choice = get_input("请选择操作: ")
        
        if choice == "0":
            break
        
        updated_fields = {}
        
        if choice == "1":
            updated_fields["name"] = get_input("请输入新的活动名称: ")
        elif choice == "2":
            updated_fields["description"] = get_input("请输入新的活动描述: ")
        elif choice == "3":
            updated_fields["event_time"] = get_input("请输入新的举办时间 (YYYY-MM-DD HH:MM): ")
        elif choice == "4":
            updated_fields["location"] = get_input("请输入新的活动地点: ")
        elif choice == "5":
            updated_fields["max_participants"] = get_int_input("请输入新的最大参与人数: ")
        elif choice == "6":
            # 修改报名截止时间
            while True:
                new_deadline = get_input("请输入新的报名截止时间 (YYYY-MM-DD HH:MM): ")
                if check_deadline_format(new_deadline):
                    break
                print("时间格式错误，请使用 YYYY-MM-DD HH:MM 格式，例如 2024-12-31 18:00")
            
            success, msg = set_activity_deadline(activity_id, new_deadline)
            print(msg)
            continue
        else:
            print("无效的选择。")
            continue
        
        if updated_fields:
            success, msg = edit_exist_activity(activity_id, updated_fields)
            print(msg)


def handle_delete_activity():
    """处理删除活动"""
    print_header("删除活动")
    
    activity_id = get_int_input("请输入要删除的活动ID: ")
    activity, found = get_activity_detail(activity_id)
    
    if not found:
        print("活动不存在。")
        return
    
    print(f"即将删除活动: {activity.get('name', '未知')}")
    
    if confirm_action("确认删除"):
        success, msg = delete_exist_activity(activity_id)
        print(msg)
    else:
        print("已取消删除。")


def handle_filter_activities(title="筛选活动"):
    """处理活动筛选"""
    filter_cond = {}
    
    while True:
        show_filter_menu()
        choice = get_input("请选择筛选方式: ")
        
        if choice == "0":
            break
        
        if choice == "1":
            # 按状态筛选
            show_status_filter_menu()
            status_choice = get_input("请选择状态: ")
            
            status_map = {
                "1": "未截止/未满",
                "2": "未截止/已满",
                "3": "已截止"
            }
            
            if status_choice in status_map:
                filter_cond["status"] = status_map[status_choice]
            elif status_choice != "0":
                print("无效的选择。")
                continue
        
        elif choice == "2":
            # 按报名情况筛选
            show_enrollment_filter_menu()
            enroll_choice = get_input("请选择报名情况: ")
            
            enroll_map = {
                "1": "未满",
                "2": "已满"
            }
            
            if enroll_choice in enroll_map:
                filter_cond["enrollment"] = enroll_map[enroll_choice]
            elif enroll_choice != "0":
                print("无效的选择。")
                continue
        
        elif choice == "3":
            # 按举办时间排序
            show_time_order_menu()
            order_choice = get_input("请选择排序方式: ")
            
            order_map = {
                "1": "asc",
                "2": "desc"
            }
            
            if order_choice in order_map:
                filter_cond["time_order"] = order_map[order_choice]
            elif order_choice != "0":
                print("无效的选择。")
                continue
        
        elif choice == "4":
            # 组合筛选
            print_header("组合筛选")
            
            # 状态筛选
            print("状态选项: 1.未截止/未满  2.未截止/已满  3.已截止  0.不筛选")
            status_choice = get_input("请选择状态（可多选，用逗号分隔，如1,2）: ")
            
            if status_choice != "0":
                status_map = {"1": "未截止/未满", "2": "未截止/已满", "3": "已截止"}
                status_list = []
                for s in status_choice.split(","):
                    s = s.strip()
                    if s in status_map:
                        status_list.append(status_map[s])
                if status_list:
                    filter_cond["status_list"] = status_list
            
            # 报名情况筛选
            print("\n报名情况: 1.未满  2.已满  0.不筛选")
            enroll_choice = get_input("请选择报名情况: ")
            
            enroll_map = {"1": "未满", "2": "已满"}
            if enroll_choice in enroll_map:
                filter_cond["enrollment"] = enroll_map[enroll_choice]
            
            # 时间排序
            print("\n排序: 1.正序（从早到晚） 2.倒序（从晚到早） 0.不排序")
            order_choice = get_input("请选择排序方式: ")
            
            order_map = {"1": "asc", "2": "desc"}
            if order_choice in order_map:
                filter_cond["time_order"] = order_map[order_choice]
        
        else:
            print("无效的选择。")
            continue
        
        # 执行筛选
        activities, success = filter_activities(filter_cond)
        if success:
            show_activity_list(activities, f"{title} - 筛选结果")
        else:
            print("筛选失败。")
        
        # 清空筛选条件，或询问是否继续筛选
        if not confirm_action("是否继续添加筛选条件"):
            break
    
    return filter_cond


def handle_join_activity(username):
    """处理报名活动"""
    print_header("报名活动")
    
    # 先显示可报名的活动
    activities, success = get_available_activities(username)
    if success:
        show_activity_list(activities, "可报名活动")
    
    activity_id = get_int_input("请输入要报名的活动ID: ")
    
    success, msg = apply_for_activity(activity_id, username)
    print(msg)


def handle_quit_activity(username):
    """处理取消报名"""
    print_header("取消报名")
    
    # 显示已报名的活动
    activities, success = get_user_joined_activities(username)
    if success:
        show_activity_list(activities, "已报名活动")
    
    activity_id = get_int_input("请输入要取消报名的活动ID: ")
    
    success, msg = cancel_activity_registration(activity_id, username)
    print(msg)


def handle_change_password(username):
    """处理修改密码"""
    print_header("修改密码")
    
    old_password = get_input("请输入旧密码: ")
    new_password = get_input("请输入新密码（至少6个字符）: ")
    confirm_password = get_input("请确认新密码: ")
    
    if new_password != confirm_password:
        print("两次输入的密码不一致。")
        return
    
    success, msg = update_user_password(username, old_password, new_password)
    print(msg)


def run():
    """运行主程序"""
    current_user = None
    
    while True:
        if current_user is None:
            show_main_menu()
            choice = get_input("请选择操作: ")
            
            if choice == "1":
                user = handle_login()
                if user:
                    current_user = user
            elif choice == "2":
                handle_register()
            elif choice == "0":
                print("感谢使用，再见！")
                break
            else:
                print("无效的选择，请重新输入。")
        
        else:
            username = current_user.get("username")
            role, _ = check_user_role(username)
            
            if role == "admin":
                show_admin_menu()
                choice = get_input("请选择操作: ")
                
                if choice == "1":
                    handle_add_activity(username)
                elif choice == "2":
                    handle_edit_activity()
                elif choice == "3":
                    handle_delete_activity()
                elif choice == "4":
                    from data_manage import get_all_activities, update_activity_status
                    activities, _ = get_all_activities()
                    activities = update_activity_status(activities)
                    show_activity_list(activities, "所有活动")
                elif choice == "5":
                    handle_filter_activities("筛选活动")
                elif choice == "6":
                    activity_id = get_int_input("请输入活动ID: ")
                    show_activity_detail(activity_id)
                elif choice == "7":
                    handle_change_password(username)
                elif choice == "0":
                    current_user = None
                    print("已退出登录。")
                else:
                    print("无效的选择，请重新输入。")
            
            else:  # student
                show_student_menu()
                choice = get_input("请选择操作: ")
                
                if choice == "1":
                    handle_filter_activities("筛选活动")
                elif choice == "2":
                    activities, success = get_user_joined_activities(username)
                    if success:
                        show_activity_list(activities, "我报名的活动")
                elif choice == "3":
                    handle_join_activity(username)
                elif choice == "4":
                    handle_quit_activity(username)
                elif choice == "5":
                    activity_id = get_int_input("请输入活动ID: ")
                    show_activity_detail(activity_id)
                elif choice == "6":
                    handle_change_password(username)
                elif choice == "0":
                    current_user = None
                    print("已退出登录。")
                else:
                    print("无效的选择，请重新输入。")


if __name__ == "__main__":
    run()
