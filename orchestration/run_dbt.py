import os
from orchestration.utils import run

def run_dbt_all() -> None:
    """
    Runs `dbt run` and `dbt test` against the local DuckDB project.
    Assumes dbt_project.yml and profiles.yml already exist in /dbt.
    """
    dbt_dir = os.path.join(os.getcwd(), "dbt")
    # Ensure duckdb path env for dbt-duckdb if needed
    env = {
        "DBT_PROFILES_DIR": dbt_dir
    }
    print("=== dbt run ===")
    run(["dbt", "run", "--project-dir", dbt_dir], env=env)
    print("=== dbt test ===")
    run(["dbt", "test", "--project-dir", dbt_dir], env=env)

if __name__ == "__main__":
    run_dbt_all()
