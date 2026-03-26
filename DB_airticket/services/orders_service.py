from database.orders_dao import OrdersDAO

class OrdersService:
    """
    订单业务 Service
    负责与订单相关的查询与操作
    """

    def __init__(self):
        self.orders_dao = OrdersDAO()

    def add_order(self, user_id, schedule_id):
        order_id = self.orders_dao.add_order(user_id, schedule_id)
        if order_id:
            return True, "订单创建成功", order_id
        else:
            return False, "订单创建失败", None


    def update_order(self, order_id, user_id=None, schedule_id=None, status=None):
        """
        封装 orders_dao.update_order，返回 (success, message)
        """
        success = self.orders_dao.update_order(
            order_id=order_id,
            user_id=user_id,
            schedule_id=schedule_id,
            status=status
        )

        if success:
            return True, f"订单 {order_id} 更新成功"
        else:
            return False, f"订单 {order_id} 更新失败或无可更新字段"


    def search_orders(self, order_id=None, user_id=None, schedule_id=None, status=None):
        """
        查询订单信息，并根据参数返回单条或多条记录
        - order_id: 精确查询单个订单，返回字典
        - 其他参数: 可组合查询，返回列表
        """
        orders = self.orders_dao.search_orders(
            order_id=order_id,
            user_id=user_id,
            schedule_id=schedule_id,
            status=status
        )

        # 如果传入 order_id，只返回单条记录
        if order_id:
            return orders[0] if orders else None

        return orders


    def has_order(self, user_id, schedule_id):
        exists = self.orders_dao.has_order(user_id, schedule_id)
        if exists:
            return True, "用户已预订该航班"
        else:
            return False, "用户未预订该航班"

