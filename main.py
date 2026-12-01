import time
from flask import Flask, render_template, request, redirect, session, jsonify, flash, url_for

import os
import queue_manager
import race
import winners
from linear import linear_search

app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET_KEY", "dev-only-key")


def name_taken(name):
    if race.room["host"] and race.room["host"].lower() == name.lower():
        return True
    for the_list in (queue_manager.waiting_queue, race.participants, winners.winners):
        if linear_search(the_list, name) != -1:
            return True
    return False


def logged_in():
    return "name" in session and session.get("code") == race.room["code"]


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/host")
def host():
    session.clear()
    session["role"] = "host"
    return redirect(url_for("auth"))


@app.route("/join")
def join():
    code = request.args.get("code", "").strip().upper()
    if code == "" or code != race.room["code"]:
        flash("Invalid Invitation Code.")
        return redirect(url_for("home"))
    session.clear()
    session["role"] = "invited"
    session["code"] = code
    return redirect(url_for("auth"))


@app.route("/auth", methods=["GET", "POST"])
def auth():
    role = session.get("role")
    if role is None:
        return redirect(url_for("home"))

    error = None
    if request.method == "POST":
        name = request.form["nickname"].strip()
        if name == "":
            error = "Please type a nickname."
        elif role == "host":
            session["code"] = race.create_room(name)
        elif name_taken(name):
            error = "That name is already in this race."
        else:
            queue_manager.enqueue(name)

        if error is None:
            session["name"] = name
            return redirect(url_for("room"))

    return render_template("auth.html", role=role, error=error)


@app.route("/room")
def room():
    if not logged_in():
        return redirect(url_for("home"))
    race.update_phase()
    name = session["name"]
    is_host = session["role"] == "host"
    invite_link = request.host_url + "join?code=" + race.room["code"]
    return render_template(
        "room.html", name=name, is_host=is_host, invite_link=invite_link,
        room=race.room, queue=queue_manager.waiting_queue,
        participants=race.participants, winners=winners.winners,
        is_winner_now=(race.room["pending"] == name),
        elapsed=time.time() - race.room["started_at"], total_seconds=race.RACE_SECONDS,
    )


@app.route("/start", methods=["POST"])
def start():
    if logged_in() and session["role"] == "host" and race.room["phase"] == "lobby":
        if not race.start_race():
            flash("You need at least 2 participants to start.")
    return redirect(url_for("room"))


@app.route("/add_dummy", methods=["POST"])
def add_dummy():
    if logged_in() and session["role"] == "host" and race.room["phase"] == "lobby":
        race.add_dummy()
    return redirect(url_for("room"))


@app.route("/decide", methods=["POST"])
def decide():
    race.update_phase()
    if logged_in() and race.room["phase"] == "deciding" and race.room["pending"] == session["name"]:
        race.winner_decides(request.form.get("choice") == "yes")
    return redirect(url_for("room"))


@app.route("/next", methods=["POST"])
def next_round():
    if logged_in() and session["role"] == "host" and race.room["phase"] == "result":
        race.next_round()
    return redirect(url_for("room"))


@app.route("/status")
def status():
    race.update_phase()
    snapshot = str([race.room["phase"], race.room["pending"] is not None, queue_manager.waiting_queue,
                    race.participants, winners.winners, race.room["message"]])
    return jsonify(signature=snapshot)


@app.route("/leave")
def leave():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
 app.run(host="0.0.0.0", debug=True)
