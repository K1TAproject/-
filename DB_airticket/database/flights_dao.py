# flights_dao.py

from database.base_dao import BaseDAO

class FlightsDAO(BaseDAO):
    """
    Flights 表对应的 DAO
    """

    def add_flight(
            self,
            flight_no,
            origin,
            destination,
            plane_model,
            capacity
    ):
        """
        插入新的航班
        返回生成的 flight_id
        """
        sql = """
            INSERT INTO Flights(flight_no, origin, destination, plane_model, capacity)
            VALUES (%s, %s, %s, %s, %s)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, (flight_no, origin, destination, plane_model, capacity))
            conn.commit()
            new_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return new_id

        except Exception as e:
            print(">>> [数据库错误][add_flight] ", e)
            return None


    def update_flight(
            self,
            flight_id,
            flight_no=None,
            origin=None,
            destination=None,
            plane_model=None,
            capacity=None
    ):
        """
        更新航班信息（可选择更新部分字段）
        返回 True/False 表示操作是否成功
        """
        fields = []
        params = []

        if flight_no is not None:
            fields.append("flight_no=%s")
            params.append(flight_no)
        if origin is not None:
            fields.append("origin=%s")
            params.append(origin)
        if destination is not None:
            fields.append("destination=%s")
            params.append(destination)
        if plane_model is not None:
            fields.append("plane_model=%s")
            params.append(plane_model)
        if capacity is not None:
            fields.append("capacity=%s")
            params.append(capacity)

        if not fields:
            print(">>> [FlightDAO] 无字段可更新")
            return False

        sql = f"UPDATE Flights SET {', '.join(fields)} WHERE flight_id=%s"
        params.append(flight_id)

        try:
            self.execute(sql, tuple(params))
            return True
        except Exception as e:
            print(">>> [数据库错误][update_flight] ", e)
            return False


    def delete_flight(self, flight_id):
        """
        删除航班
        返回 True/False 表示操作是否成功
        """
        sql = "DELETE FROM Flights WHERE flight_id=%s"
        try:
            affected = self.execute(sql, (flight_id,))
            if affected and affected > 0:
                return True
            else:
                print(f">>> [FlightDAO] 删除失败或航班ID {flight_id} 不存在")
                return False
        except Exception as e:
            print(">>> [数据库错误][delete_flight] ", e)
            return False


    def search_flights(
            self,
            flight_id=None,
            flight_no=None,
            origin=None,
            destination=None,
            plane_model=None,
            capacity=None
    ):
        """
        查询航班信息，始终返回 list[dict]。
        """
        sql = "SELECT * FROM Flights WHERE 1=1"
        params = []

        if flight_id is not None:
            sql += " AND flight_id=%s"
            params.append(flight_id)
        if flight_no is not None:
            sql += " AND flight_no=%s"
            params.append(flight_no)
        if origin is not None:
            sql += " AND origin=%s"
            params.append(origin)
        if destination is not None:
            sql += " AND destination=%s"
            params.append(destination)
        if plane_model is not None:
            sql += " AND plane_model=%s"
            params.append(plane_model)
        if capacity is not None:
            sql += " AND capacity=%s"
            params.append(capacity)

        sql += " ORDER BY flight_id"

        return self.fetch_all(sql, tuple(params))


