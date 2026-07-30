from pydantic import BaseModel, Field


class PaginationParams(BaseModel):

    page: int = Field(default=1, ge=1)

    page_size: int = Field(default=10, ge=1, le=100)

    def paginate(statement, page: int, page_size: int):

        offset = (page - 1) * page_size

        return (

            statement

            .offset(offset)

            .limit(page_size)

        )
    
    