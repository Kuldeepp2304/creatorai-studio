"""Pydantic structured output schemas for all Gemini AI tools."""

from typing import List, Optional
from pydantic import BaseModel, Field


# 1. Idea Generator
class ContentIdeaItem(BaseModel):
    title: str
    idea_description: str
    content_concept: str
    opening_hook: str
    target_audience: str
    content_format: str
    suggested_duration: str
    storytelling_direction: str
    audience_appeal: str
    difficulty: str
    thumbnail_idea: str
    cta: str


class IdeaBatchResponse(BaseModel):
    ideas: List[ContentIdeaItem]


# 2. Script Writer
class SceneItem(BaseModel):
    scene_number: int
    time_range: str
    setting: str
    dialogue_or_voiceover: str
    facial_expression: str
    camera_direction: str
    visual_suggestion: str
    bgm_cue: str


class VideoScriptResponse(BaseModel):
    title: str
    opening_hook: str
    full_script: str
    scene_breakdown: List[SceneItem]
    dialogues: str
    character_personalities: str
    facial_expressions: str
    camera_directions: str
    visual_suggestions: str
    bgm_suggestions: str
    ending: str
    cta: str


# 3. SEO Studio & Title Analysis
class TitleAnalysis(BaseModel):
    analyzed_title: str
    relevance_score: str
    clarity_score: str
    readability_score: str
    search_intent: str
    audience_relevance: str
    improvement_tips: List[str]


class YouTubeSEOResponse(BaseModel):
    titles: List[str]
    description: str
    keywords: List[str]
    tags: List[str]
    thumbnail_text: str
    hashtags: List[str]
    search_phrases: List[str]
    chapters: List[str]
    title_analysis: TitleAnalysis


class InstagramSEOResponse(BaseModel):
    reel_caption: str
    keywords: List[str]
    hashtags: List[str]
    opening_caption: str
    reel_cover_text: str
    cta: str
    title_analysis: TitleAnalysis


class FacebookSEOResponse(BaseModel):
    video_description: str
    reel_caption: str
    keywords: List[str]
    hashtags: List[str]
    engagement_questions: List[str]
    cta: str
    title_analysis: TitleAnalysis


class KeywordResearchResponse(BaseModel):
    primary_keywords: List[str]
    long_tail_keywords: List[str]
    question_keywords: List[str]
    content_angles: List[str]
    disclaimer: str


# 4. Captions & Hashtags
class CaptionResponse(BaseModel):
    caption_options: List[str]
    keywords: List[str]
    hashtags: List[str]
    cta_suggestions: List[str]
    emoji_suggestions: List[str]


class HashtagResponse(BaseModel):
    broad_hashtags: List[str]
    niche_hashtags: List[str]
    community_hashtags: List[str]


# 5. Multi-Platform Content Generator
class YouTubePackage(BaseModel):
    title: str
    description: str
    keywords: List[str]
    thumbnail_concept: str
    opening_hook: str


class InstagramPackage(BaseModel):
    reel_hook: str
    caption: str
    hashtags: List[str]
    cover_text: str
    cta: str


class FacebookPackage(BaseModel):
    reel_caption: str
    description: str
    keywords: List[str]
    engagement_question: str


class MultiPlatformResponse(BaseModel):
    youtube: Optional[YouTubePackage] = None
    instagram: Optional[InstagramPackage] = None
    facebook: Optional[FacebookPackage] = None


# 6. Thumbnail Studio
class ThumbnailStudioResponse(BaseModel):
    thumbnail_ideas: List[str]
    headline_options: List[str]
    image_prompt: str
    color_palette: List[str]
    layout_recommendation: str
    background_suggestion: str


# 7. Content Calendar
class CalendarEntryProposal(BaseModel):
    day_offset: int = Field(description="0-based day offset from start_date")
    topic: str
    platform: str = Field(description="youtube, instagram, or facebook")
    content_type: str
    hook: str
    notes: str


class CalendarPlanResponse(BaseModel):
    entries: List[CalendarEntryProposal]


# 8. Research (Trends & Competitors)
class TrendAngleItem(BaseModel):
    topic: str
    relevance: str
    content_angle: str
    hook: str
    related_keywords: List[str]


class TrendAnalysisResponse(BaseModel):
    ai_suggested_angles: List[TrendAngleItem]
    summary_notes: str


class CompetitorAnalysisResponse(BaseModel):
    observed_topics: List[str]
    content_formats: List[str]
    frequently_covered_subjects: List[str]
    potential_content_gaps: List[str]
    actionable_takeaways: List[str]


# 9. Analytics AI Insights
class AnalyticsInsightResponse(BaseModel):
    top_performing_topics: List[str]
    observed_patterns: List[str]
    areas_for_improvement: List[str]
    future_experiments: List[str]
