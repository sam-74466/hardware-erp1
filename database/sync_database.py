from sqlalchemy import inspect, text
from database.connection import engine


def get_sql_type(column):
    return str(column.type)


def sync_database(base_classes):
    inspector = inspect(engine)

    with engine.begin() as conn:

        for Base in base_classes:

            for table_name, table in Base.metadata.tables.items():

                # Create table if it doesn't exist
                if table_name not in inspector.get_table_names():
                    table.create(engine)
                    print(f"✅ Created table: {table_name}")
                    continue

                # Existing columns
                existing_columns = [
                    c["name"]
                    for c in inspector.get_columns(table_name)
                ]

                # Add missing columns
                for column in table.columns:

                    if column.name not in existing_columns:

                        sql = (
                            f"ALTER TABLE {table_name} "
                            f"ADD COLUMN IF NOT EXISTS "
                            f"{column.name} "
                            f"{get_sql_type(column)}"
                        )

                        try:
                            conn.execute(text(sql))
                            print(
                                f"✅ Added: "
                                f"{table_name}.{column.name}"
                            )

                        except Exception as e:
                            print(
                                f"❌ Error adding "
                                f"{table_name}.{column.name}"
                            )
                            print(e)

    print("\n🚀 Database synchronized.")