import math 

def paginate(statement, page: int, page_size: int):

    offset = (page - 1) * page_size

    return (

        statement

        .offset(offset)

        .limit(page_size)

    )
    
def create_pagination_info(
    page: int,
    page_size: int,
    total_items: int,
):

    return {

        "page": page,

        "page_size": page_size,

        "total_items": total_items,

        "total_pages": math.ceil(
            total_items / page_size
        )
        if total_items
        else 0,

    }