# user_service.py

from database.users_dao import UsersDAO
from database.orders_dao import OrdersDAO

class UserService:
    """
    用户业务逻辑服务类
    """

    def __init__(self):
        self.users_dao = UsersDAO()
        self.orders_dao = OrdersDAO()

    def add_user(self, name, id_card, phone=None, email=None):
        """
        添加新用户
        :param name: 姓名
        :param id_card: 身份证号
        :param phone: 电话
        :param email: 邮箱
        :return: (success: bool, message: str, user_id: int or None)
        """
        try:
            user_id = self.users_dao.add_user(name, id_card, phone, email)
            if user_id:
                return True, f"用户 {name} 添加成功", user_id
            else:
                return False, "用户添加失败", None
        except Exception as e:
            return False, f"用户添加失败，错误：{e}", None


    # ---------------- 更新 ----------------
    def update_user(self, user_id, name=None, phone=None, email=None):
        """
        更新用户信息（Service 层封装）
        """
        print(f">>> [UserService] update_user 调用: user_id={user_id}, "
              f"name={name}, phone={phone}, email={email}")

        success = self.users_dao.update_user(user_id, name=name, phone=phone, email=email)

        if success:
            return True, "用户信息更新成功"
        else:
            return False, "用户信息更新失败"

    def search_user(self, id_card):
        """
        封装 DAO 查询
        """
        user = self.users_dao.search_user(id_card)
        if user:
            return True, "查询成功", user
        else:
            return False, "未查询到用户", None


    def login(self, name, id_card):
        """
        用户登录逻辑：仅判断身份，不打印 UI 信息
        :return: (success, message, user)
        """
        success, msg, user = self.search_user(id_card)
        if not success or not user:
            return False, "用户不存在，请先注册。", None

        if user["name"] != name:
            return False, "姓名与身份证号不匹配。", None

        return True, "登录成功。", user


    def register_user(self, name, id_card, phone=None, email=None):
        """
        注册用户
        - 若用户已存在：返回 (False, "用户已存在", None)
        - 若注册成功：返回 (True, "注册成功", user_id)
        """
        success, msg, user = self.search_user(id_card)
        print(msg)

        if user:
            return False, "注册失败：身份证已存在", None

        # 创建新用户
        add_success, add_msg, user_id = self.add_user(name, id_card, phone, email)
        return add_success, add_msg, user_id

