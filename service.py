from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_direct_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.DirectMessages)

    direct_messages_all = query.all()
    direct_messages_all = (
        [new_data.to_dict() for new_data in direct_messages_all]
        if direct_messages_all
        else direct_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"direct_messages_all": direct_messages_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """z_UwMIhUCKhJKAftVcOl0bB8zvBlgoF5rpQDC7PCipY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """z_UwMIhUCKhJKAftVcOl0bB8zvBlgoF5rpQDC7PCipY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    subscriber_id: Union[int, float] = raw_data.subscriber_id
    channel_id: Union[int, float] = raw_data.channel_id
    subscribed_at_dt: str = convert_to_datetime(raw_data.subscribed_at_dt)

    record_to_be_added = {
        "channel_id": channel_id,
        "subscriber_id": subscriber_id,
        "subscribed_at_dt": subscribed_at_dt,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    subscriber_id: Union[int, float] = raw_data.subscriber_id
    channel_id: Union[int, float] = raw_data.channel_id
    subscribed_at_dt: str = convert_to_datetime(raw_data.subscribed_at_dt)

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "channel_id": channel_id,
            "subscriber_id": subscriber_id,
            "subscribed_at_dt": subscribed_at_dt,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_videos(
    request: Request,
    db: Session,
):

    query = db.query(models.Videos)

    videos_all = query.all()
    videos_all = (
        [new_data.to_dict() for new_data in videos_all] if videos_all else videos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_all": videos_all},
    }
    return res


async def get_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Videos)
    query = query.filter(and_(models.Videos.id == id))

    videos_one = query.first()

    videos_one = (
        (videos_one.to_dict() if hasattr(videos_one, "to_dict") else vars(videos_one))
        if videos_one
        else videos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_one": videos_one},
    }
    return res


async def post_videos(
    request: Request,
    db: Session,
    raw_data: schemas.PostVideos,
):
    uploader_id: Union[int, float] = raw_data.uploader_id
    title: str = raw_data.title
    description: str = raw_data.description
    video_url: str = raw_data.video_url
    thumbnail_url: str = raw_data.thumbnail_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    view_count: Union[int, float] = raw_data.view_count
    video_visibility: str = raw_data.video_visibility
    video_category: str = raw_data.video_category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "video_url": video_url,
        "view_count": view_count,
        "description": description,
        "uploader_id": uploader_id,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "video_category": video_category,
        "duration_seconds": duration_seconds,
        "video_visibility": video_visibility,
    }
    new_videos = models.Videos(**record_to_be_added)
    db.add(new_videos)
    db.commit()
    db.refresh(new_videos)
    videos_inserted_record = new_videos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_inserted_record": videos_inserted_record},
    }
    return res


async def put_videos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVideosId,
):
    id: str = raw_data.id
    uploader_id: Union[int, float] = raw_data.uploader_id
    title: str = raw_data.title
    description: str = raw_data.description
    video_url: str = raw_data.video_url
    thumbnail_url: str = raw_data.thumbnail_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    view_count: Union[int, float] = raw_data.view_count
    video_visibility: str = raw_data.video_visibility
    video_category: str = raw_data.video_category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Videos)
    query = query.filter(and_(models.Videos.id == id))
    videos_edited_record = query.first()

    if videos_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "video_url": video_url,
            "view_count": view_count,
            "description": description,
            "uploader_id": uploader_id,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "video_category": video_category,
            "duration_seconds": duration_seconds,
            "video_visibility": video_visibility,
        }.items():
            setattr(videos_edited_record, key, value)

        db.commit()

        db.refresh(videos_edited_record)

        videos_edited_record = (
            videos_edited_record.to_dict()
            if hasattr(videos_edited_record, "to_dict")
            else vars(videos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_edited_record": videos_edited_record},
    }
    return res


async def delete_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Videos)
    query = query.filter(and_(models.Videos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        videos_deleted = record_to_delete.to_dict()
    else:
        videos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_deleted": videos_deleted},
    }
    return res


async def get_direct_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DirectMessages)
    query = query.filter(and_(models.DirectMessages.id == id))

    direct_messages_one = query.first()

    direct_messages_one = (
        (
            direct_messages_one.to_dict()
            if hasattr(direct_messages_one, "to_dict")
            else vars(direct_messages_one)
        )
        if direct_messages_one
        else direct_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"direct_messages_one": direct_messages_one},
    }
    return res


async def post_direct_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostDirectMessages,
):
    thread_uuid: str = raw_data.thread_uuid
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    message_content: str = raw_data.message_content
    media_attachment_url: str = convert_to_datetime(raw_data.media_attachment_url)
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "sender_id": sender_id,
        "read_at_dt": read_at_dt,
        "sent_at_dt": sent_at_dt,
        "thread_uuid": thread_uuid,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
        "message_content": message_content,
        "media_attachment_url": media_attachment_url,
    }
    new_direct_messages = models.DirectMessages(**record_to_be_added)
    db.add(new_direct_messages)
    db.commit()
    db.refresh(new_direct_messages)
    direct_messages_inserted_record = new_direct_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"direct_messages_inserted_record": direct_messages_inserted_record},
    }
    return res


async def put_direct_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDirectMessagesId,
):
    id: str = raw_data.id
    thread_uuid: str = raw_data.thread_uuid
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    message_content: str = raw_data.message_content
    media_attachment_url: str = convert_to_datetime(raw_data.media_attachment_url)
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DirectMessages)
    query = query.filter(and_(models.DirectMessages.id == id))
    direct_messages_edited_record = query.first()

    if direct_messages_edited_record:
        for key, value in {
            "id": id,
            "sender_id": sender_id,
            "read_at_dt": read_at_dt,
            "sent_at_dt": sent_at_dt,
            "thread_uuid": thread_uuid,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
            "message_content": message_content,
            "media_attachment_url": media_attachment_url,
        }.items():
            setattr(direct_messages_edited_record, key, value)

        db.commit()

        db.refresh(direct_messages_edited_record)

        direct_messages_edited_record = (
            direct_messages_edited_record.to_dict()
            if hasattr(direct_messages_edited_record, "to_dict")
            else vars(direct_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"direct_messages_edited_record": direct_messages_edited_record},
    }
    return res


async def delete_direct_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DirectMessages)
    query = query.filter(and_(models.DirectMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        direct_messages_deleted = record_to_delete.to_dict()
    else:
        direct_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"direct_messages_deleted": direct_messages_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    google_id: str = raw_data.google_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    channel_name: str = raw_data.channel_name
    channel_banner_url: str = raw_data.channel_banner_url
    bio: str = raw_data.bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "google_id": google_id,
        "avatar_url": avatar_url,
        "channel_name": channel_name,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "channel_banner_url": channel_banner_url,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    google_id: str = raw_data.google_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    channel_name: str = raw_data.channel_name
    channel_banner_url: str = raw_data.channel_banner_url
    bio: str = raw_data.bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "google_id": google_id,
            "avatar_url": avatar_url,
            "channel_name": channel_name,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "channel_banner_url": channel_banner_url,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJndXRhbGFsYWtzaG1pcHJhbmF2aUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJiYWM0YWM4ZTUxNTY0ZTI3YjUxY2YyMWMxYjVlMjFjMyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJwcmFuYXZpIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg1NDkwNzIyLCAiZXhwaXJ5X3RpbWUiOiAxNzg1NDkwNzIyfenQZBASAnm7wiLffGQNiJtH28HIufO_fh457a3Lc-Ab9VaHGQCOCkr0nTWs4JSj4XsTQjwmFfOk9YAwiYwicAg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f44b24d36c6c4aeba6fdfa70aefbc1be",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """z_UwMIhUCKhJKAftVcOl0bB8zvBlgoF5rpQDC7PCipY=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
