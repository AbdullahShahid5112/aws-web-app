"""
NeonDB Database Connector - STUDY IMPLEMENTATION SKELETON
Participants will implement this connector to integrate with NeonDB

This file contains TODO items that participants need to complete during the study.
"""

from dotenv import load_dotenv
import logging
from .base_connector import BaseDatabaseConnector
from typing import Any, Dict, List, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from datetime import datetime
from typing import List, Dict, Any
# Neon DB connection URL (replace with yours)


load_dotenv()

# logging.basicConfig()
# logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
logger = logging.getLogger(__name__)
SQLALCHEMY_DATABASE_URI = os.getenv("NEON_CONNECTION_STRING")


class NeonConnector(BaseDatabaseConnector):
    """
    NeonDB database connector for TPC-C application

    Participants will implement connection management and query execution
    for NeonDB during the UX study.
    """

    def __init__(self):
        """
        Initialize NeonDB connection

        TODO: Implement NeonDB connection initialization
        - Read configuration from environment variables
        - Set up PostgreSQL connection to NeonDB
        - Configure connection parameters and SSL settings
        - Handle connection pooling if needed

        Environment variables to use:
        - NEON_CONNECTION_STRING: PostgreSQL connection string for NeonDB
        """
        super().__init__()

        # TODO: Initialize NeonDB connection
        self.connection = None

        # TODO: Read configuration from environment
        self.connection_string = os.getenv("NEON_CONNECTION_STRING")
        if not self.connection_string:
            raise ValueError(
                "NEON_CONNECTION_STRING is not set in environment variables")
        # TODO: Validate required configuration
        # TODO: Initialize PostgreSQL client and connection

        self.engine = create_engine(
            self.connection_string,
            pool_pre_ping=True,
        )
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine)

    def test_connection(self) -> bool:
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                # fetchone returns tuple like (1,)
                if result.fetchone()[0] == 1:
                    logger.info("NeonDB connection test successful.")
                    return True
            return False
        except Exception as e:
            logger.error(f"NeonDB connection test failed: {str(e)}")
            return False

    def execute_query(
        self, query: str, params: Optional[tuple] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute SQL query on NeonDB

        TODO: Implement query execution
        - Handle parameterized queries safely
        - Convert PostgreSQL results to standard format
        - Handle PostgreSQL-specific data types
        - Implement proper error handling
        - Log query performance for study metrics

        Args:
            query: SQL query string
            params: Optional query parameters

        Returns:
            List of dictionaries representing query results
        """
        try:
            # TODO: Implement query execution
            # TODO: Handle parameterized queries
            # TODO: Convert results to standard format
            # TODO: Log performance metrics
            # TODO: Replace with actual implementation

            with self.engine.connect() as connection:
                if params:
                    result = connection.execute(text(query), params)
                else:
                    result = connection.execute(text(query))

                rows = result.fetchall()
                columns = result.keys()

                # Convert rows to list of dicts
                results = [dict(zip(columns, row)) for row in rows]
                return results
        except Exception as e:
            logger.error(f"NeonDB query execution failed: {str(e)}")
            raise

    def get_provider_name(self) -> str:
        """Return the provider name"""
        return self.provider_name

    def close_connection(self):
        """
        Close database connections

        TODO: Implement connection cleanup
        - Close PostgreSQL client connections`
        - Clean up any connection pools
        - Log connection closure for study metrics
        """
        try:
            # TODO: Implement connection cleanup
            # TODO: Close client connections
            # TODO: Log cleanup completion

            self.engine.dispose()
            logger.info("NeonDB connection closed and pool disposed.")

            pass
        except Exception as e:
            logger.error(f"Connection cleanup failed: {str(e)}")

    def get_warehouses(self):
        query = 'SELECT * FROM warehouse'
        return self.execute_query(query)

    from datetime import datetime
    from sqlalchemy import text

    def execute_new_order(self, warehouse_id: int, district_id: int, customer_id: int, items: list):
        """
        Create a new order, insert order lines, update stock, and add entry to new_order table.

        Args:
            warehouse_id (int): Warehouse ID
            district_id (int): District ID
            customer_id (int): Customer ID
            items (list): List of {"item_id": int, "quantity": int}
        Returns:
            dict: {"success": True, "order_id": ...} or {"success": False, "error": ...}
        """
        session = self.SessionLocal()
        try:
            # 1️⃣ Generate new order_id
            order_id = session.execute(
                text('SELECT COALESCE(MAX(o_id), 0) + 1 FROM "order"')
            ).scalar()

            entry_d = datetime.now()
            carrier_id = None
            ol_cnt = len(items)

            # 2️⃣ Insert into orders table
            session.execute(
                text("""
                    INSERT INTO "order" (o_id, o_w_id, o_d_id, o_c_id, o_entry_d, o_carrier_id, o_ol_cnt, o_all_local)
                    VALUES (:order_id, :w_id, :d_id, :c_id, :entry_d, :carrier_id, :ol_cnt, :all_local)
                """),
                {
                    "order_id": order_id,
                    "w_id": warehouse_id,
                    "d_id": district_id,
                    "c_id": customer_id,
                    "entry_d": entry_d,
                    "carrier_id": carrier_id,
                    "ol_cnt": ol_cnt,
                    "all_local": 1,  # assuming all items are local
                }
            )

            # 3️⃣ Insert order lines and update stock
            line_number = 1
            for item in items:
                i_id = item.get("item_id") or item.get("i_id")
                qty = item["quantity"]

                # Fetch stock quantity and item price
                stock_row = session.execute(
                    text("""
                        SELECT s_quantity, i_price 
                        FROM stock 
                        JOIN item ON stock.s_i_id = item.i_id
                        WHERE s_i_id = :i_id AND s_w_id = :w_id
                    """),
                    {"i_id": i_id, "w_id": warehouse_id}
                ).fetchone()

                if not stock_row:
                    raise ValueError(
                        f"Item {i_id} not found in warehouse {warehouse_id}")
                if stock_row.s_quantity < qty:
                    raise ValueError(f"Not enough stock for item {i_id}")

                amount = qty * stock_row.i_price

                # Insert into order_line
                session.execute(
                    text("""
                        INSERT INTO order_line 
                        (ol_o_id, ol_w_id, ol_d_id, ol_number, ol_i_id, ol_supply_w_id, ol_quantity, ol_amount, ol_dist_info)
                        VALUES (:o_id, :w_id, :d_id, :number, :i_id, :s_w_id, :qty, :amt, :dist_info)
                    """),
                    {
                        "o_id": order_id,
                        "w_id": warehouse_id,
                        "d_id": district_id,
                        "number": line_number,
                        "i_id": i_id,
                        "s_w_id": warehouse_id,  # assuming same warehouse
                        "qty": qty,
                        "amt": amount,
                        "dist_info": "SAMPLE_DIST_INFO"  # non-null value
                    }
                )

                # Update stock quantity
                session.execute(
                    text("""
                        UPDATE stock
                        SET s_quantity = s_quantity - :qty
                        WHERE s_w_id = :w_id AND s_i_id = :i_id
                    """),
                    {"qty": qty, "w_id": warehouse_id, "i_id": i_id}
                )

                line_number += 1

            # 4️⃣ Insert into new_order table
            session.execute(
                text("""
                    INSERT INTO new_order (no_o_id, no_d_id, no_w_id)
                    VALUES (:o_id, :d_id, :w_id)
                """),
                {"o_id": order_id, "d_id": district_id, "w_id": warehouse_id}
            )

            session.commit()
            return {"success": True, "order_id": order_id}

        except Exception as e:
            session.rollback()
            return {"success": False, "error": str(e)}
        finally:
            session.close()

    def execute_payment(
        self, warehouse_id: int, district_id: int, customer_id: int, amount: float
    ) -> Dict[str, Any]:
        """Execute TPC-C Payment transaction"""
        session = self.SessionLocal()
        try:
            # 1️⃣ Update customer balance
            session.execute(
                text("""
                        UPDATE customer
                        SET c_balance = c_balance + :amount
                        WHERE c_w_id = :w_id AND c_d_id = :d_id AND c_id = :c_id
                    """),
                {"amount": amount, "w_id": warehouse_id,
                    "d_id": district_id, "c_id": customer_id}
            )

            # 2️⃣ Fetch updated balance
            customer_row = session.execute(
                text("""
                        SELECT c_balance
                        FROM customer
                        WHERE c_w_id = :w_id AND c_d_id = :d_id AND c_id = :c_id
                    """),
                {"w_id": warehouse_id, "d_id": district_id, "c_id": customer_id}
            ).fetchone()

            new_balance = float(
                customer_row.c_balance) if customer_row else None

            # 3️⃣ Insert into history table
            session.execute(
                text("""
                        INSERT INTO history (h_c_id, h_c_d_id, h_c_w_id, h_amount, h_date)
                        VALUES (:c_id, :d_id, :w_id, :amount, NOW())
                    """),
                {"c_id": customer_id, "d_id": district_id,
                    "w_id": warehouse_id, "amount": amount}
            )

            session.commit()

            return {
                "success": True,
                "customer_id": customer_id,
                "amount": amount,
                "new_balance": new_balance
            }

        except Exception as e:
            session.rollback()
            return {"success": False, "error": str(e)}
        finally:
            session.close()

    def get_stock_level(self, warehouse_id: int, district_id: int, threshold: int) -> Dict[str, Any]:
        """
        Execute TPC-C Stock Level transaction:
        Returns the count of items in a district's warehouse with stock below a threshold.

        Args:
            warehouse_id (int): Warehouse ID
            district_id (int): District ID
            threshold (int): Stock threshold

        Returns:
            dict: {"success": True, "low_stock_count": int} or {"success": False, "error": ...}
        """
        session = self.SessionLocal()
        try:
            result = session.execute(
                text("""
                    SELECT COUNT(*) AS low_stock_count
                    FROM stock s
                    JOIN district d
                    ON d.d_w_id = s.s_w_id
                    AND d.d_id = :d_id
                    WHERE s.s_w_id = :w_id
                    AND s.s_quantity < :threshold
                """),
                {"w_id": warehouse_id, "d_id": district_id, "threshold": threshold}
            ).fetchone()

            return {"success": True, "low_stock_count": result.low_stock_count if result else 0}

        except Exception as e:
            logger.error(f"Failed to get stock level: {str(e)}")
            return {"success": False, "error": str(e)}
        finally:
            session.close()

    def get_orders(
        self,
        warehouse_id: Optional[int] = None,
        district_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """Fetch orders with optional filters and pagination"""
        try:
            where_clauses = []
            params = []

            if warehouse_id:
                where_clauses.append("o.o_w_id = %s")
                params.append(warehouse_id)
            if district_id:
                where_clauses.append("o.o_d_id = %s")
                params.append(district_id)
            if customer_id:
                where_clauses.append("o.o_c_id = %s")
                params.append(customer_id)
            if status:
                if status.lower() == "new":
                    where_clauses.append("no.no_o_id IS NOT NULL")
                elif status.lower() == "delivered":
                    where_clauses.append("no.no_o_id IS NULL")

            where_sql = "WHERE " + \
                " AND ".join(where_clauses) if where_clauses else ""

            query = f"""
                    SELECT o.*, c.c_first, c.c_middle, c.c_last,
                        CASE WHEN no.no_o_id IS NOT NULL THEN 'New' ELSE 'Delivered' END AS status
                    FROM "order" o
                    JOIN customer c ON c.c_w_id = o.o_w_id AND c.c_d_id = o.o_d_id AND c.c_id = o.o_c_id
                    LEFT JOIN new_order no ON no.no_w_id = o.o_w_id AND no.no_d_id = o.o_d_id AND no.no_o_id = o.o_id
                    {where_sql}
                    ORDER BY o.o_entry_d DESC
                    LIMIT %s OFFSET %s
                """
            params.extend([limit, offset])

            result = self.execute_query(query, tuple(params))

            # Get total count for pagination
            count_query = f"SELECT COUNT(*) as total FROM \"order\" o LEFT JOIN new_order no ON no.no_w_id = o.o_w_id AND no.no_d_id = o.o_d_id AND no.no_o_id = o.o_id {where_sql}"
            total_count_result = self.execute_query(
                count_query, tuple(params[:-2]))
            total_count = total_count_result[0]["total"] if total_count_result else 0

            has_next = offset + limit < total_count
            has_prev = offset > 0

            return {
                "orders": result,
                "total_count": total_count,
                "limit": limit,
                "offset": offset,
                "has_next": has_next,
                "has_prev": has_prev,
            }

        except Exception as e:
            logger.error(f"Get orders DB error: {str(e)}")
            return {
                "orders": [],
                "total_count": 0,
                "limit": limit,
                "offset": offset,
                "has_next": False,
                "has_prev": False,
            }

    def execute_delivery(self, warehouse_id: int, carrier_id: int) -> Dict[str, Any]:
        """Execute TPC-C Delivery transaction in Neon DB"""
        try:
            # 1. Get the oldest undelivered order for each district in the warehouse
            query_select_orders = """
                SELECT o_id, o_d_id
                FROM "order"
                WHERE o_w_id = %s AND o_carrier_id IS NULL
                ORDER BY o_d_id, o_entry_d
            """
            orders = self.execute_query(query_select_orders, (warehouse_id,))
            if not orders:
                return {"success": True, "message": "No pending orders found"}

            results = []

            for order in orders:
                o_id = order["o_id"]
                o_d_id = order["o_d_id"]

                # 2. Update the order to set the carrier
                query_update_order = """
                    UPDATE "order"
                    SET o_carrier_id = %s
                    WHERE o_id = %s
                """
                # Wrap tuple in a list if your execute_query uses executemany internally
                self.execute_query(query_update_order, [(carrier_id, o_id)])

                # 3. Update all order lines with delivery date
                query_update_lines = """
                    UPDATE order_line
                    SET ol_delivery_d = NOW()
                    WHERE ol_o_id = %s
                """
                self.execute_query(query_update_lines, [(o_id,)])

                # 4. Calculate total amount for this order
                query_total = """
                    SELECT SUM(ol_amount) as total_amount
                    FROM order_line
                    WHERE ol_o_id = %s
                """
                total_result = self.execute_query(query_total, [(o_id,)])
                total_amount = total_result[0]["total_amount"] if total_result else 0.0

                results.append({
                    "order_id": o_id,
                    "district_id": o_d_id,
                    "total_amount": total_amount
                })

            return {"success": True, "delivered_orders": results}

        except Exception as e:
            logger.error(f"Neon delivery transaction error: {str(e)}")
            return {"success": False, "error": str(e)}

    def insert_test_data(connector):
        queries = [
            """INSERT INTO warehouse (w_id, w_name) VALUES (1, 'Test Warehouse') ON CONFLICT (w_id) DO NOTHING;""",
            """INSERT INTO district (d_id, d_w_id, d_name) VALUES (1, 1, 'Test District') ON CONFLICT (d_id) DO NOTHING;""",
            """INSERT INTO customer (c_id, c_w_id, c_d_id, c_first, c_last)
            VALUES (1, 1, 1, 'Test', 'User') ON CONFLICT (c_id) DO NOTHING;""",
            """INSERT INTO item (i_id, i_name, i_price, i_data)
            VALUES (1, 'Test Item', 10.0, 'Sample') ON CONFLICT (i_id) DO NOTHING;""",
            """INSERT INTO "order" (o_id, o_w_id, o_d_id, o_c_id, o_entry_d)
            VALUES (1, 1, 1, 1, NOW()) ON CONFLICT (o_id) DO NOTHING;"""
        ]

        for q in queries:
            connector.execute_query(q)
