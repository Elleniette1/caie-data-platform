from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions

from gmft.core.auto_lazy import AutoTableFormatter, AutoTableDetector
from gmft_pymupdf import PyMuPDFDocument
import requests

from utils import filters
from pydantic import ValidationError
from collections import defaultdict
import pandas as pd
import numpy as np
from rich.console import Console
import multiprocessing

console = Console()

class ParseHandler:
        
    al_papers = []
    al_options = []
    ig_papers = []
    ig_options = []
    nto_papers = []
    nto_options = []
    
    pipeline_options = PdfPipelineOptions(
        accelerator_options = AcceleratorOptions(num_threads=multiprocessing.cpu_count(), device=AcceleratorDevice.CPU),
        generate_page_images=False,
        generate_table_images=False,
        generate_picture_images=False,
        queue_max_size = 20,
        pdf_backend="dlparse_v2",
        do_ocr=False
    )
    dc = DocumentConverter(allowed_formats=[InputFormat.PDF], format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)})
    
    detector = AutoTableDetector()
    formatter = AutoTableFormatter()
    
    def parse(self, link: str, board: str | None = None, merge: bool = True, normalize: bool = True, force: bool = False):
        if not force:
            tables = self.__parser(link)
        else:
            tables = self.__backupparser(link)
        if tables:
            mergedtables = self.__merge(tables) if merge else tables
            normalized1 = [self.__normalize_columns(table) for table in mergedtables] if normalize else mergedtables
            normalized2 = [self.__normalize_data(table, board) for table in normalized1] if (normalize and board) else normalized1
            return normalized2
        else:
            console.log(f"No tables found for {link}")
            return []
                    
    
    @staticmethod
    def __normalize_columns(df: pd.DataFrame):

        # Row Promotion
        if df.columns[1:].isin(["", None, np.nan, "0", 0]).any():
            try:
                df.columns = df.iloc[0]
                df = df.drop(df.index[0])
            except Exception as e:
                console.log(f"Failed to promote row to header: {e} \n {df.head()}")
                raise
        
        # Column Cleaning
        for i in range(4):
            filter = "|".join(filters.COLUMNS.keys())
            df.columns = df.columns.astype(str).str.replace("\\n", "", regex=False).str.strip().str.replace("  ", " ")
            df.columns = df.columns.str.lower().str.replace(filter, lambda m: filters.COLUMNS[m.group()], regex=True).str.strip()
        return df
    
    @staticmethod
    def __normalize_data(df: pd.DataFrame, model: str):
        buffer = {}
        data = df.loc[:, ~df.columns.isin(["subj_code", "session", "combination", "option", "max_mark"])]
        
        for i, row in data.iterrows():
            if buffer:
                for column in data.columns:
                    if not row[column]: # type: ignore
                        data.at[i, column] = buffer.pop(column, None)
                        row = data.loc[int(i)] # type: ignore
    
            try:
                filters.MODEL[model].model_validate(row.to_dict())
            
            except ValidationError:
                console.log(f"Validation failed for row {i} with data: \n{row.to_dict()}")
                for column in data.columns:
                    parts = str(row[column]).strip().split(" ")
                    try:
                        if len(parts) > 1:
                            buffer[column] = int(float(parts[1]))
                        data.at[i, column] = int(float(parts[0]))
                    except TypeError:
                        console.log(f"Failed to parse row {i}: \n{row.to_dict()}")
                        raise
        
        df[data.columns] = data
        return df
    
    def __parser(self, link: str):
        req = requests.get(link)
        if req.status_code == 200:
            doc = PyMuPDFDocument(stream=req.content, filename=link)
            tables = []
            for page in doc:
                tables += self.detector.extract(page)
            dfs = [self.formatter.format(table).df() for table in tables]
            if (len(dfs) >= 2) and (not any(df.isnull().any(axis=1).any() for df in dfs)): # If there is less than 2 tables or if any of the tables have empty cells, fallback to docling.
                return dfs
            else:
                console.log(f"Table detection failed for {link}, falling back to docling parser.")
                return self.__backupparser(link)
    
    def __backupparser(self, link: str):
        doc = self.dc.convert(link).document
        tables = doc.tables
        return [table.export_to_dataframe(doc=doc) for table in tables]
    
    @staticmethod
    def __merge(tables: list[pd.DataFrame]):
        runs = defaultdict(list)
        for table in tables:
            runs[tuple(table.columns)].append(table)
        merged =  [pd.concat(run, ignore_index=True) for run in runs.values()]
        return merged