"""
Database Manager Module
-----------------------

This module contains the DataManager class, which is responsible for managing database connections and queries for the catchment data API.
"""
import sqlalchemy as sqa
import pandas as pd
from catchment_data_api.database import get_local_dir, DATABASE_FILE
from catchment_data_api._deprecation import renamed_method
import os

#: The database tables, by what they hold.
TABLES = {
    "national_herd": "2012_to_2020_herd_numbers",
    "livestock": "livestock_data_table",
    "forest": "forest_database_table",
    "grass": "grass_database_table",
    "cultivated": "cult_database_table",
    "peat": "peat_database_table",
    "lucas": "lucas_database_table",
    "msa": "biodiversity_database_table",
}


class DataManager:
    """
    A class to manage database connections and queries for the catchment data API. 
    It provides methods to access environmental and agricultural data stored in 
    a SQLite database.

    Attributes:
        database_dir (str): The directory path where the database file is located.
        engine (sqa.engine.base.Engine): The SQLAlchemy engine instance for database connections.
    """
    def __init__(self):
        """
        Initializes the DataManager class, setting up the database directory and creating
        the database engine for SQLite connections.
        """
        self.database_dir = get_local_dir()
        self.engine = self.data_engine_creator()

    def data_engine_creator(self):
        """
        Creates a SQLAlchemy engine for connecting to the SQLite database.

        Returns:
            sqa.engine.base.Engine: An engine instance connected to the SQLite database.
        """
        database_path = os.path.abspath(
            os.path.join(self.database_dir, DATABASE_FILE)
        )
        engine_url = f"sqlite:///{database_path}"

        return sqa.create_engine(engine_url)
    
    # DEPRECATED_NAME: misspelt name kept for one release (0.1.4)
    data_engine_creater = renamed_method("data_engine_creator", "data_engine_creater")  # DEPRECATED_NAME

    def _read_table(self, table, index_col=None):
        """
        Reads a whole table from the database.

        Args:
            table (str): The table name (a value of ``TABLES``).
            index_col (list, optional): Columns to use as the index.

        Returns:
            pandas.DataFrame: The table.
        """
        return pd.read_sql(sqa.text(f'SELECT * FROM "{table}"'), self.engine, index_col=index_col)

    def get_national_herd_raw(self):
        """
        Retrieves raw national herd numbers from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing raw national herd numbers, indexed by cohorts.
        """
        dataframe = self._read_table(TABLES["national_herd"], index_col=["Cohorts"])

        dataframe.iloc[: ,1:] *= 1000

        return dataframe

    def get_catchment_livestock_data(self):
        """
        Retrieves livestock data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing livestock data for various catchments.
        """
        dataframe = self._read_table(TABLES["livestock"])

        return dataframe
    

    def get_catchment_forest_data(self):
        """
        Retrieves forest data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing forest data for various catchments.
        """
        dataframe = self._read_table(TABLES["forest"])

        return dataframe
    

    def get_catchment_grass_data(self):
        """
        Retrieves grassland data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing grassland data for various catchments.
        """
        dataframe = self._read_table(TABLES["grass"])

        return dataframe
    

    def get_catchment_cultivated_data(self):
        """
        Retrieves cultivated land data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing cultivated land data for various catchments.
        """        
        dataframe = self._read_table(TABLES["cultivated"])

        return dataframe
    

    def get_catchment_peat_data(self):
        """
        Retrieves peatland data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing peatland data for various catchments.
        """
        dataframe = self._read_table(TABLES["peat"])

        return dataframe
    

    def get_catchment_lucas_data(self):
        """
        Retrieves LUCAS data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing LUCAS survey data for various catchments.
        """        
        dataframe = self._read_table(TABLES["lucas"])

        return dataframe
    
    def get_catchment_msa_data(self):
        """
        Retrieves Mean Species Abundance (MSA) data for catchments from the database.

        Returns:
            pandas.DataFrame: A DataFrame containing MSA survey data for various catchments.
        """        
        dataframe = self._read_table(TABLES["msa"])

        return dataframe