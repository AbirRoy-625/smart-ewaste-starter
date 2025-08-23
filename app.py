import streamlit as st
import pandas as pd
from auth import signup, login
from auction import init_data, get_user_items, add_user_item, update_data

# ---------------- App Title ----------------
st.title("♻️ Smart E-Waste Auction Portal")

# ---------------- Session Setup ----------------
if "user" not in st.session_state:
    st.session_state["user"] = None
if "role" not in st.session_state:
    st.session_state["role"] = None
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# ---------------- Login / Signup ----------------
if not st.session_state["logged_in"]:
    menu = ["Login", "Signup"]
    choice = st.sidebar.selectbox("Menu", menu)

    if choice == "Signup":
        st.subheader("Create Account")
        new_user = st.text_input("Username")
        new_pass = st.text_input("Password", type="password")
        role = st.selectbox("Role", ["user", "company"])

        if st.button("Signup"):
            if signup(new_user, new_pass, role):
                st.success("✅ Account created successfully! Go to Login.")
            else:
                st.error("⚠️ Username already exists.")

    elif choice == "Login":
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            role = login(username, password)
            if role:
                st.session_state["user"] = username
                st.session_state["role"] = role
                st.session_state["logged_in"] = True
                st.success(f"Welcome {username} ({role})")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")

# ---------------- After Login ----------------
else:
    st.sidebar.success(f"Logged in as {st.session_state['user']} ({st.session_state['role']})")
    username = st.session_state["user"]
    role = st.session_state["role"]
    init_data(st.session_state)

    # -------- USER PORTAL --------
    if role == "user":
        st.header(f"👤 User Portal - {username}")

        # Post new item
        st.subheader("Post New Item")
        item_name = st.text_input("Item Name")
        item_desc = st.text_area("Item Description")
        base_price = st.number_input("Base Price (₹)", min_value=0, step=10)

        if st.button("Submit Item"):
            if item_name:
                new_item = {
                    "name": item_name,
                    "desc": item_desc,
                    "base_price": base_price,
                    "bids": []
                }
                add_user_item(st.session_state, username, new_item)
                st.success(f"✅ Item '{item_name}' posted successfully!")
                st.rerun()
            else:
                st.error("⚠️ Please enter an item name")

        # Show user’s items and bids
        st.subheader("📦 Your Items & Bids")
        items = get_user_items(st.session_state, username)

        if items:
            for idx, item in enumerate(items):
                st.markdown(f"### {item['name']}")
                st.write(item["desc"])
                st.write(f"Base Price: ₹{item['base_price']}")

                if item["bids"]:
                    sorted_bids = sorted(item["bids"], key=lambda x: x["amount"], reverse=True)
                    for bid in sorted_bids:
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"💰 {bid['company']} offered ₹{bid['amount']}")
                        with col2:
                            if st.button(f"Accept Bid ({bid['company']})", key=f"accept_{idx}_{bid['company']}"):
                                items.pop(idx)
                                st.session_state["auction_items"][username] = items
                                update_data(st.session_state)
                                st.success(f"✅ You accepted {bid['company']}'s bid of ₹{bid['amount']} for {item['name']}")
                                st.rerun()
                else:
                    st.info("No bids yet.")
        else:
            st.info("No items posted yet.")

    # -------- COMPANY PORTAL --------
    elif role == "company":
        st.header(f"🏭 Company Portal - {username}")
        auction_data = st.session_state["auction_items"]

        # Select item to bid
        all_items = []
        for owner, items in auction_data.items():
            for item in items:
                all_items.append({"owner": owner, **item})

        if all_items:
            selected_item = st.selectbox("Select Item", [f"{i['name']} (by {i['owner']})" for i in all_items])
            bid_amount = st.number_input("Bid Amount (₹)", min_value=0, step=10)

            if st.button("Place Bid"):
                for owner, items in auction_data.items():
                    for item in items:
                        if f"{item['name']} (by {owner})" == selected_item:
                            if bid_amount >= item["base_price"]:
                                item["bids"].append({"company": username, "amount": bid_amount})
                                update_data(st.session_state)
                                st.success(f"✅ Bid placed successfully by {username}!")
                                st.rerun()
                            else:
                                st.error("⚠️ Bid must be higher than base price!")
        else:
            st.warning("No items available for bidding.")

        # Show all items with bids
        st.subheader("📊 Current Bids")
        for owner, items in auction_data.items():
            for item in items:
                st.markdown(f"### {item['name']} (Owner: {owner})")
                st.write(item["desc"])
                st.write(f"Base Price: ₹{item['base_price']}")
                if item["bids"]:
                    df = pd.DataFrame(item["bids"])
                    st.table(df.sort_values(by="amount", ascending=False))
                    highest = max(item["bids"], key=lambda x: x["amount"])
                    st.success(f"💰 Highest Bid: {highest['company']} with ₹{highest['amount']}")
                else:
                    st.info("No bids yet.")


# import streamlit as st
# from auth import signup, login
# from auction import init_data, get_user_items, add_user_item, update_data
# import pandas as pd

# st.title("♻️ Smart E-Waste Auction Portal")

# # ---------------- Session Setup ----------------
# if "user" not in st.session_state:
#     st.session_state["user"] = None
# if "role" not in st.session_state:
#     st.session_state["role"] = None
# if "logged_in" not in st.session_state:
#     st.session_state["logged_in"] = False

# # ---------------- Login / Signup ----------------
# if not st.session_state["logged_in"]:
#     menu = ["Login", "Signup"]
#     choice = st.sidebar.selectbox("Menu", menu)

#     if choice == "Signup":
#         st.subheader("Create Account")
#         new_user = st.text_input("Username")
#         new_pass = st.text_input("Password", type="password")
#         role = st.selectbox("Role", ["user", "company"])

#         if st.button("Signup"):
#             if signup(new_user, new_pass, role):
#                 st.success("✅ Account created successfully! Go to Login.")
#             else:
#                 st.error("⚠️ Username already exists.")

#     elif choice == "Login":
#         st.subheader("Login")
#         username = st.text_input("Username")
#         password = st.text_input("Password", type="password")

#         if st.button("Login"):
#             role = login(username, password)
#             if role:
#                 st.session_state["user"] = username
#                 st.session_state["role"] = role
#                 st.session_state["logged_in"] = True
#                 st.success(f"Welcome {username} ({role})")
#                 st.rerun()
#             else:
#                 st.error("❌ Invalid credentials")

# # ---------------- After Login ----------------
# else:
#     st.sidebar.success(f"Logged in as {st.session_state['user']} ({st.session_state['role']})")
#     username = st.session_state["user"]
#     role = st.session_state["role"]
#     init_data(st.session_state)

#     # -------- USER PORTAL --------
#     if role == "user":
#         st.header(f"👤 User Portal - {username}")

#         # Post new item
#         st.subheader("Post New Item")
#         item_name = st.text_input("Item Name")
#         item_desc = st.text_area("Item Description")
#         base_price = st.number_input("Base Price (₹)", min_value=0, step=10)

#         if st.button("Submit Item"):
#             if item_name:
#                 new_item = {"name": item_name, "desc": item_desc, "base_price": base_price, "bids": []}
#                 add_user_item(st.session_state, username, new_item)
#                 st.success(f"✅ Item '{item_name}' posted successfully!")
#                 st.rerun()
#             else:
#                 st.error("⚠️ Please enter an item name")

#         # Show user’s items and bids
#         st.subheader("📦 Your Items & Bids")
#         items = get_user_items(st.session_state, username)

#         if items:
#             for idx, item in enumerate(items):
#                 st.markdown(f"### {item['name']}")
#                 st.write(item["desc"])
#                 st.write(f"Base Price: ₹{item['base_price']}")

#                 if item["bids"]:
#                     sorted_bids = sorted(item["bids"], key=lambda x: x["amount"], reverse=True)
#                     for bid in sorted_bids:
#                         col1, col2 = st.columns([3, 1])
#                         with col1:
#                             st.write(f"💰 {bid['company']} offered ₹{bid['amount']}")
#                         with col2:
#                             if st.button(f"Accept Bid ({bid['company']})", key=f"accept_{idx}_{bid['company']}"):
#                                 items.pop(idx)
#                                 st.session_state["auction_items"][username] = items
#                                 update_data(st.session_state)
#                                 st.success(f"✅ You accepted {bid['company']}'s bid of ₹{bid['amount']} for {item['name']}")
#                                 st.rerun()
#                 else:
#                     st.info("No bids yet.")
#         else:
#             st.info("No items posted yet.")

#     # -------- COMPANY PORTAL --------
#     elif role == "company":
#         st.header(f"🏭 Company Portal - {username}")
#         auction_data = st.session_state["auction_items"]

#         # Select item to bid
#         all_items = []
#         for owner, items in auction_data.items():
#             for item in items:
#                 all_items.append({"owner": owner, **item})

#         if all_items:
#             selected_item = st.selectbox("Select Item", [f"{i['name']} (by {i['owner']})" for i in all_items])
#             bid_amount = st.number_input("Bid Amount (₹)", min_value=0, step=10)

#             if st.button("Place Bid"):
#                 for owner, items in auction_data.items():
#                     for item in items:
#                         if f"{item['name']} (by {owner})" == selected_item:
#                             if bid_amount >= item["base_price"]:
#                                 item["bids"].append({"company": username, "amount": bid_amount})
#                                 update_data(st.session_state)
#                                 st.success(f"✅ Bid placed successfully by {username}!")
#                                 st.rerun()
#                             else:
#                                 st.error("⚠️ Bid must be higher than base price!")
#         else:
#             st.warning("No items available for bidding.")

#         # Show all items with bids
#         st.subheader("📊 Current Bids")
#         for owner, items in auction_data.items():
#             for item in items:
#                 st.markdown(f"### {item['name']} (Owner: {owner})")
#                 st.write(item["desc"])
#                 st.write(f"Base Price: ₹{item['base_price']}")
#                 if item["bids"]:
#                     df = pd.DataFrame(item["bids"])
#                     st.table(df.sort_values(by="amount", ascending=False))
#                     highest = max(item["bids"], key=lambda x: x["amount"])
#                     st.success(f"💰 Highest Bid: {highest['company']} with ₹{highest['amount']}")
#                 else:
#                     st.info("No bids yet.")
