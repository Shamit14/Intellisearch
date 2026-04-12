from pydantic import BaseModel, Field, EmailStr, AnyHttpUrl
from typing import Annotated, Optional, List
from datetime import datetime


class User(BaseModel):
    username: Annotated[
        str,
        Field(
            ...,
            min_length=3,
            max_length=50,
            description="name of the user",
            examples=["shamit"],
        ),
    ]
    email: Annotated[
        EmailStr,
        Field(
            ..., description="E-mail of the user", examples=["daveshamit1@gmail.com"]
        ),
    ]


class UserCreate(User):
    password: Annotated[
        str, Field(..., min_length=8, max_length=72, description="password of the user")
    ]


class UserLogin(BaseModel):
    email: Annotated[
        EmailStr,
        Field(
            ..., description="E-mail of the user", examples=["daveshamit1@gmail.com"]
        ),
    ]
    password: Annotated[
        str, Field(..., min_length=8, max_length=72, description="password of the user")
    ]


class UserResponse(User):
    id: Annotated[int, Field(..., description="id of the user", examples=["1"])]
    is_active: Annotated[bool, Field(..., description="Is user active")]
    is_admin: Annotated[bool, Field(..., description="Is user admin")]
    created_at: Annotated[datetime, Field(..., description="Account creation time")]

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: Annotated[str, Field(..., description="JWT access token")]
    token_type: Annotated[str, Field(default="bearer")]


class TokenData(BaseModel):
    email: Annotated[
        Optional[EmailStr], Field(default=None, description="User email from token")
    ]


class SearchRequest(BaseModel):
    query: Annotated[
        str, Field(..., min_length=1, max_length=500, description="Search Query")
    ]
    top_k: Annotated[
        int, Field(default=10, gt=0, le=50, description="number of results")
    ]
    min_score: Annotated[
        float, Field(default=0.0, ge=0.0, le=1.0, description="Minimum reverence Score")
    ]
    source_filter: Annotated[
        Optional[str], Field(default=None, description="filter by source domain")
    ]


class SearchResult(BaseModel):
    title: Annotated[str, Field(..., description="Result title")]
    snippet: Annotated[str, Field(..., description="Result snippet")]
    url: Annotated[AnyHttpUrl, Field(..., description="Result URL")]
    score: Annotated[float, Field(..., description="Relevance score")]
    source: Annotated[Optional[str], Field(default=None, description="Source domain")]


class SearchResponse(BaseModel):
    query: Annotated[str, Field(..., description="Original search query")]
    results: Annotated[
        List[SearchResult], Field(..., description="List of search results")
    ]
    total: Annotated[int, Field(..., description="Total number of results")]
    insight: Annotated[
        Optional[str], Field(default=None, description="AI generated insight")
    ]


class AdminStats(BaseModel):
    total_documents: Annotated[
        int, Field(..., description="Total documents in ChromaDB")
    ]
    total_users: Annotated[int, Field(..., description="Total registered users")]
    collection_name: Annotated[str, Field(..., description="ChromaDB collection name")]


class RecrawlRequest(BaseModel):
    url: Annotated[AnyHttpUrl, Field(..., description="Website URL to recrawl")]
    max_pages: Annotated[
        int, Field(default=10, gt=0, le=100, description="Max pages to crawl")
    ]
