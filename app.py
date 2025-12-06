import streamlit as st
from auth import init_session_state, login_form, register_form, logout
from database import DatabaseManager

# Page configuration
st.set_page_config(
    page_title="Todo App",
    page_icon="📝",
    layout="wide"
)

def main():
    init_session_state()
    
    st.title("📝 Todo Application")
    
    # Check if user is authenticated
    if not st.session_state.authenticated:
        show_auth_page()
    else:
        show_todo_app()

def show_auth_page():
    """Display authentication page"""
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        login_form()
    
    with tab2:
        register_form()

def show_todo_app():
    """Display main todo application"""
    # Header with user info and logout
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.write(f"Welcome, **{st.session_state.user['username']}**!")
    
    with col2:
        if st.button("Logout", type="secondary"):
            logout()
    
    st.divider()
    
    # Add new todo section
    st.subheader("Add New Todo")
    
    with st.form("add_todo_form"):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            todo_title = st.text_input("Todo Title", placeholder="Enter your task...")
        
        with col2:
            todo_description = st.text_area("Description (optional)", placeholder="Add details...")
        
        submitted = st.form_submit_button("Add Todo", type="primary")
        
        if submitted and todo_title:
            db = DatabaseManager()
            success, message = db.add_todo(
                st.session_state.user['id'], 
                todo_title, 
                todo_description
            )
            
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)
        elif submitted:
            st.error("Please enter a todo title")
    
    st.divider()
    
    # Display todos
    st.subheader("Your Todos")
    
    db = DatabaseManager()
    todos = db.get_todos(st.session_state.user['id'])
    
    if not todos:
        st.info("No todos yet. Add your first todo above!")
    else:
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            show_completed = st.checkbox("Show completed todos", value=True)
        with col2:
            show_pending = st.checkbox("Show pending todos", value=True)
        
        # Filter todos based on selection
        filtered_todos = []
        for todo in todos:
            if (todo['completed'] and show_completed) or (not todo['completed'] and show_pending):
                filtered_todos.append(todo)
        
        # Display filtered todos
        for todo in filtered_todos:
            with st.container():
                col1, col2, col3, col4 = st.columns([0.5, 3, 1, 1])
                
                with col1:
                    # Checkbox for completion status
                    is_completed = st.checkbox(
                        "", 
                        value=todo['completed'], 
                        key=f"checkbox_{todo['id']}"
                    )
                    
                    # Update completion status if changed
                    if is_completed != todo['completed']:
                        success, message = db.update_todo_status(todo['id'], is_completed)
                        if success:
                            st.rerun()
                        else:
                            st.error(message)
                
                with col2:
                    # Todo title and description
                    if todo['completed']:
                        st.markdown(f"~~{todo['title']}~~")
                    else:
                        st.markdown(f"**{todo['title']}**")
                    
                    if todo['description']:
                        st.caption(todo['description'])
                
                with col3:
                    # Creation date
                    st.caption(f"Created: {todo['created_at'].strftime('%Y-%m-%d')}")
                
                with col4:
                    # Delete button
                    if st.button("🗑️", key=f"delete_{todo['id']}", help="Delete todo"):
                        success, message = db.delete_todo(todo['id'])
                        if success:
                            st.success("Todo deleted!")
                            st.rerun()
                        else:
                            st.error(message)
                
                st.divider()

if __name__ == "__main__":
    main()
