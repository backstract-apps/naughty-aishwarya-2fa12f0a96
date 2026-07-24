from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DirectMessages(BaseModel):
    thread_uuid: str
    sender_id: int
    recipient_id: int
    message_content: Optional[str]=None
    media_attachment_url: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDirectMessages(BaseModel):
    thread_uuid: str
    sender_id: int
    recipient_id: int
    message_content: Optional[str]=None
    media_attachment_url: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    subscriber_id: int
    channel_id: int
    subscribed_at_dt: Optional[Any]=None


class ReadSubscriptions(BaseModel):
    subscriber_id: int
    channel_id: int
    subscribed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    google_id: Optional[str]=None
    display_name: str
    avatar_url: Optional[str]=None
    channel_name: Optional[str]=None
    channel_banner_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    google_id: Optional[str]=None
    display_name: str
    avatar_url: Optional[str]=None
    channel_name: Optional[str]=None
    channel_banner_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Videos(BaseModel):
    uploader_id: int
    title: str
    description: Optional[str]=None
    video_url: str
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    video_visibility: Optional[str]=None
    video_category: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVideos(BaseModel):
    uploader_id: int
    title: str
    description: Optional[str]=None
    video_url: str
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    video_visibility: Optional[str]=None
    video_category: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSubscriptions(BaseModel):
    subscriber_id: int = Field(...)
    channel_id: int = Field(...)
    subscribed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    subscriber_id: int = Field(...)
    channel_id: int = Field(...)
    subscribed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVideos(BaseModel):
    uploader_id: int = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    video_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[int]=None
    view_count: Optional[int]=None
    video_visibility: Optional[str]=None
    video_category: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVideosId(BaseModel):
    id: str = Field(..., max_length=100)
    uploader_id: int = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    video_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[int]=None
    view_count: Optional[int]=None
    video_visibility: Optional[str]=None
    video_category: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDirectMessages(BaseModel):
    thread_uuid: str = Field(..., max_length=100)
    sender_id: int = Field(...)
    recipient_id: int = Field(...)
    message_content: Optional[str]=None
    media_attachment_url: Optional[str]=None
    sent_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDirectMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    thread_uuid: str = Field(..., max_length=100)
    sender_id: int = Field(...)
    recipient_id: int = Field(...)
    message_content: Optional[str]=None
    media_attachment_url: Optional[str]=None
    sent_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    google_id: Optional[str]=None
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    channel_name: Optional[str]=None
    channel_banner_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    google_id: Optional[str]=None
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    channel_name: Optional[str]=None
    channel_banner_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVideosIdQueryParams(BaseModel):
    """Query parameter validation for get_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVideosIdQueryParams(BaseModel):
    """Query parameter validation for delete_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDirectMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_direct_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDirectMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_direct_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
