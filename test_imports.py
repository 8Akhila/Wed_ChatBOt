#!/usr/bin/env python
"""Test if all imports work correctly"""
import sys

try:
    print("Testing imports...")
    
    print("  - Testing langchain_text_splitters...")
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    print("  [OK] langchain_text_splitters imported")
    
    print("  - Testing langchain_core...")
    from langchain_core.prompts import PromptTemplate
    print("  [OK] langchain_core imported")
    
    print("  - Testing langchain_community...")
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS
    print("  [OK] langchain_community imported")
    
    print("  - Testing langchain_groq...")
    from langchain_groq import ChatGroq
    print("  [OK] langchain_groq imported")
    
    print("  - Testing all app imports...")
    from app import app
    print("  [OK] app.py imports successful!")
    
    print("\n[SUCCESS] All imports working correctly!")
    sys.exit(0)
    
except ImportError as e:
    print(f"\n[ERROR] Import error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\n[ERROR] Error: {e}")
    sys.exit(1)

