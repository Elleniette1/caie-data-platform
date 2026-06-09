import pipeline.base

class filters:
    COLUMNS = {
        
    }
    LINKS = {

    }
    MODEL = {
        "ALPaper": pipeline.base.AlPaperRow, 
        "ALOption": pipeline.base.AlOptionRow,
        "IGCSEPaper": pipeline.base.IgPaperRow, 
        "IGCSEOption": pipeline.base.IgOptionRow,
        "NTOPaper": pipeline.base.NtoPaperRow, 
        "NTOOption": pipeline.base.NtoOptionRow
    }
    SUBJECTS = {
        
    }
    SCHEDULE1 = r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})"
    SCHEDULE2 = r"(.*?)\s*\(?(\d{4})\)?"

class schemas:
    pass