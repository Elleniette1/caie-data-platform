import pandas as pd
from pipeline.parse import ParseHandler
from scrapy import Selector
import requests
from rich.console import Console
from pipeline.utils import filters

console = Console()

class Scheduler:
    
    links = {
        "AL":"https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-advanced/cambridge-international-as-and-a-levels/grade-threshold-tables/",
        "IGCSE":"https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-upper-secondary/cambridge-igcse/grade-threshold-tables/"
    }
    
    subjects = pd.DataFrame()
    sessions = pd.DataFrame()
    schedule = pd.DataFrame()
    weightings = pd.DataFrame()
    
    def __init__(self):
        self.so_df = self.__stageone()
        self.schedule = self.__stagetwo()
        self.weightings = self.__get_weightings()
    
    def __stageone(self) -> pd.DataFrame:
        
        list1 = []

        for board in self.links:
            req = requests.get(self.links[board])
            if req.status_code == 200:
                output = req.content
                links = ['https://www.cambridgeinternational.org' + link for link in Selector(text=output).css('div.feature li a::attr(href)').getall()]
                texts = [text for text in Selector(text=output).css('div.feature li a::attr(title)').getall()]
                years = [year for year in texts]
            console.log(f"Found {len(links)} links for {board}")
            df = pd.DataFrame({"link": links, "board": board})
            list1.append(df)
        
        so_df = pd.concat(list1, ignore_index=True)
        so_df["month"] = so_df["text"].str.extract(filters.SCHEDULE1)[0]
        so_df["year"]  = so_df["text"].str.extract(filters.SCHEDULE1)[1]
        so_df["series"] = so_df["month"] + " " + so_df["year"]
        so_df = so_df[["link","board","series","month","year" ]]
        
        return so_df
    
    def __stagetwo(self) -> pd.DataFrame:
        so_df = self.so_df
        list2 = []
        with console.status(f"Processing {len(so_df)} schedule links...") as status:
            for row in so_df.itertuples():
                req = requests.get(row.link)
                if req.status_code == 200:
                    output = req.content
                    links = ['https://www.cambridgeinternational.org' + link for link in Selector(text=output).css('div.feature a::attr(href)').getall()]
                    text = [text for text in Selector(text=output).css('div.feature a::attr(title)').getall()]
                    list2.append(pd.DataFrame({"link": links, "text": text, "board": row.board, "series": row.series, "month": row.month, "year": row.year}))
        st_df = pd.concat(list2, ignore_index=True)
        st_df.loc[st_df['link'].astype(str).str.contains("9-1"), "board"] = "NTO"
        st_df['subject_name'] = st_df['text'].astype(str).str.extract(filters.SCHEDULE2)[0].str.split("grade threshold").str[0].str.strip()
        st_df['subject_code'] = st_df['text'].astype(str).str.extract(filters.SCHEDULE2)[1]
        st_df = st_df.loc[~st_df['subject_name'].str.contains("Double", case="lower"),["link", "board", "series", "month", "year", "subject_name", "subject_code"]]
        return st_df
    
    def __get_weightings(self) -> pd.DataFrame:
        
        with open("pipeline/data/weightings.csv", "r") as f:
            weightings = pd.read_csv(f)
            if not weightings.empty:
                return weightings
            
        link = "https://www.cambridgeinternational.org/images/206341-syllabus-component-weighting-factors.pdf"
        df = ParseHandler().parse("https://www.cambridgeinternational.org/images/206341-syllabus-component-weighting-factors.pdf", merge = True, force = True)[0]
        df.drop_duplicates(subset=["Syllabus Code", "Component"],inplace=True)
        return df
    
    def __get_subjects_and_sessions(self):
        pass