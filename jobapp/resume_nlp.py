# -*- coding: utf-8 -*-
"""
CV NLP – Resume Analysis & Scoring
"""

import os
import re
import string

import pandas as pd

from nltk.tokenize import TweetTokenizer
import PyPDF2
import docx2txt

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ResumeAnalysis():

    def __init__(
        self,
        resumedata=os.path.abspath('cvdata/UpdatedResumeDataSet.csv'),
        result="results/",
        rank="rank/",
        models_path=os.path.abspath('model'),
        jobapplicationfolder=os.path.abspath('jobs')
    ):
        self.resumedata = resumedata
        self.result = result
        self.rank = rank
        self.models_path = models_path
        self.jobapplicationfolder = jobapplicationfolder


    # ---------------- TEXT EXTRACTION ---------------- #

    def pdftotext(self, filepath):
        text = ""
        try:
            with open(filepath, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted
        except:
            text = ""

        return text


    def extract_text_from_docx(self, filepath):
        try:
            txt = docx2txt.process(filepath)
            return txt.replace("\t", " ") if txt else ""
        except:
            return ""


    def convertresumefileToText(self, filepath):
        ext = filepath.split(".")[-1].lower()

        if ext == "pdf":
            return self.pdftotext(filepath)

        elif ext == "docx":
            return self.extract_text_from_docx(filepath)

        return ""


    # ---------------- IMPROVED MATCHING FUNCTION ---------------- #

    def score_resume(self, resume_text, job_description):
        """
        Hybrid scoring system:

        - 70% TF-IDF Cosine Similarity
        - 30% Keyword Matching Bonus

        Returns score between 0 and 10
        """

        if not resume_text or not job_description:
            return 0

        try:
            # ---- COSINE SIMILARITY PART ----
            documents = [resume_text, job_description]

            tfidf = TfidfVectorizer(stop_words='english').fit_transform(documents)

            similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])

            cosine_score = similarity[0][0] * 7   # weighted 70%

            # ---- KEYWORD MATCHING PART ----

            resume = resume_text.lower()
            job = job_description.lower()

            resume_words = set(resume.split())
            job_words = set(job.split())

            common = resume_words.intersection(job_words)

            if job_words:
                keyword_score = (len(common) / len(job_words)) * 3   # weighted 30%
            else:
                keyword_score = 0

            final_score = cosine_score + keyword_score

            if final_score > 10:
                final_score = 10

            return round(final_score, 2)

        except Exception as e:
            print("Error in scoring:", e)
            return 0
