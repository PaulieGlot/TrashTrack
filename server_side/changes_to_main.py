from fastapi import FastAPI, HTTPException, status, Response, Depends
from fastapi.security import OAuth2PasswordRequestForm
from db.schema import (
    UserCreate,
    UserInDB,
    UserPublic,
    WalkCreate,
    WalkSchema,
    GeojsonFeatureSchema,
    GeojsonGeometrySchema,
    GeojsonPropertiesSchema,
)
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user_id,
)

# Add inside your lifespan() right after await connect_to_database():
# await users_collection.create_index("user_name", unique=True)
# await walks_collection.create_index("walk_creator_id")


#####################################################
#                   AUTH & USERS                    #
#####################################################

@api_instance.post('/users', status_code=status.HTTP_201_CREATED, response_model=UserPublic)
async def create_user(payload: UserCreate):
    existing_user = await users_collection.find_one({"user_name": payload.user_name})
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )
    new_user = UserInDB(
        user_name=payload.user_name,
        hashed_password=hash_password(payload.password)
    )
    await users_collection.insert_one(new_user.model_dump(by_alias=True))
    return UserPublic.model_validate(new_user.model_dump(by_alias=True))
    
@api_instance.post('/login')
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    username = form_data.username.strip().lower()
    user = await users_collection.find_one({"user_name": username})
    if user is None or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user["_id"])
    return {"access_token": access_token, "token_type": "bearer"}
    
@api_instance.get('/users/me', status_code=status.HTTP_200_OK, response_model=UserPublic)
async def retrieve_current_user(current_user_id: UUID = Depends(get_current_user_id)):
    user = await users_collection.find_one({"_id": current_user_id})
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    return UserPublic.model_validate(user)
    
@api_instance.put('/users/me', status_code=status.HTTP_200_OK)
async def update_current_user(
    user_name: str,
    current_user_id: UUID = Depends(get_current_user_id)):
    clean_name = user_name.strip().lower()
    if not clean_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username cannot be empty")
    existing = await users_collection.find_one({"user_name": clean_name, "_id": {"$ne": current_user_id}})
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    await users_collection.update_one(
        {"_id": current_user_id},
        {"$set": {"user_name": clean_name}}
    )
    return {"message": "User updated successfully"}
    
@api_instance.delete('/users/me', status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(current_user_id: UUID = Depends(get_current_user_id)):
    result = await users_collection.delete_one({"_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    await walks_collection.update_many(
        {"walk_creator_id": current_user_id},
        {"$set": {"walk_creator_id": DELETED_USER_ID}}
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#####################################################
#                      WALKS                        #
#####################################################

@api_instance.get('/walks', status_code=status.HTTP_200_OK, response_model=list[WalkSchema])
async def list_my_walks(current_user_id: UUID = Depends(get_current_user_id)):
    cursor = walks_collection.find({"walk_creator_id": current_user_id})
    walks = await cursor.to_list(length=1000)
    return [WalkSchema.model_validate(w) for w in walks]

@api_instance.post('/walks', status_code=status.HTTP_201_CREATED, response_model=WalkSchema)
async def create_walk(
    walk_in: WalkCreate,
        current_user_id: UUID = Depends(get_current_user_id)):    walk = WalkSchema(        walk_creator_id=current_user_id,        walk_coords=walk_in.walk_coords,        walk_weight_oz=walk_in.walk_weight_oz    )    walk_data = walk.model_dump(by_alias=True)    result = await walks_collection.insert_one(walk_data)    await users_collection.update_one(        {"_id": current_user_id},        {"$push": {"user_walks": result.inserted_id}}    )    weight_per_point_oz = (        walk.walk_weight_oz / len(walk.walk_coords) if walk.walk_coords else 0
    )    geojson_features = [        GeojsonFeatureSchema(            geometry=GeojsonGeometrySchema(coordinates=coords),            properties=GeojsonPropertiesSchema(                walk_id=walk.walk_id,                weight_oz=weight_per_point_oz            )        ).model_dump(by_alias=True, mode="python")        for coords in walk.walk_coords    ]    if geojson_features:        await geojson_collection.insert_many(geojson_features)    return walk
    
@api_instance.delete('/walks/{walk_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_walk(
    walk_id: UUID,
    current_user_id: UUID = Depends(get_current_user_id)):
    walk = await walks_collection.find_one({"_id": walk_id})
    if walk is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Walk not found")
    if walk["walk_creator_id"] != current_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this walk")
    await walks_collection.delete_one({"_id": walk_id})
    await users_collection.update_one(
        {"_id": current_user_id},
        {"$pull": {"user_walks": walk_id}}
    )
    await geojson_collection.delete_many({"properties.walk_id": walk_id})
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#####################################################
#                   REPORTS                         #
#####################################################

@api_instance.get('/geojson', status_code=status.HTTP_200_OK)
async def retrieve_my_geojson(current_user_id: UUID = Depends(get_current_user_id)):    user_walks = await walks_collection.find(        {"walk_creator_id": current_user_id},        {"_id": 1}    ).to_list(length=None)    walk_ids = [w["_id"] for w in user_walks]    cursor = geojson_collection.find({"properties.walk_id": {"$in": walk_ids}})    features = await cursor.to_list(length=None)    for feature in features:        feature.pop("_id", None)    geojson_data = {"type": "FeatureCollection", "features": features}    return JSONResponse(        content=jsonable_encoder(geojson_data),        headers={"Content-Disposition": 'attachment; filename="trashtrack.geojson"'}    )@api_instance.get("/plot", status_code=status.HTTP_200_OK)
async def get_my_plot(current_user_id: UUID = Depends(get_current_user_id)):    walks = await walks_collection.find(        {"walk_creator_id": current_user_id},        {"walk_weight_oz": 1, "_id": 0}    ).to_list(length=1000)    # Keep David's Matplotlib plotting logic below using `walks`