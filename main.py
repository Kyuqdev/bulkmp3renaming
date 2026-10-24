import os, eyed3, shutil
from yt_dlp import YoutubeDL
from mutagen.id3 import ID3
import json
from time import sleep


def rename_mp3(mp3file, replaced, replacement) -> str:
    newfile = mp3file.replace(replaced, replacement)
    os.rename(mp3file, newfile)
    return newfile


def clear_con() -> None:
    os.system('cls' if os.name == 'nt' else 'clear')


def hasfiles(a) -> bool:
    if len(a) > 0:
        return True
    else:
        input("This function requires mp3 files to be present!")
        return False


def isint(element: any) -> bool:
    if element is None:
        return False
    try:
        int(element)
        return True
    except ValueError:
        return False


def listit(x) -> None:
    if len(x) != 0:
        for i in range(len(x)):
            print(i+1, x[i])
    else:
        print("List is empty!")


mp3_list = []

jsonfile = "paths.json" if os.path.isfile("paths.json") else "path.json"

with open(jsonfile, "r", encoding="utf-8") as file:
    settings = json.load(file)
    # settings["Mp3s"]
    # settings["Temporary"]
    # settings["Cookies"]
    # settings["InitMp3Dir"]
    for i in settings:
        if i.endswith("/") and i != "/":
            os.makedirs(settings[i], exist_ok=True)

modetext = """Console commands:
            h - shows this command list
            ls - list mp3 files
            rm - remove all mp3 files
            download - downloads a yt playlist with a link;
            rename - replaces parts of file names with other parts;
            randrem - removes random letters from the file names;
            meta - accesses metadata of mp3s;
            tag - adds shortened album name tag to the mp3 name ;
            place - puts music into folders set in 'path.json';
            exit - exits the program
            """

reload = True

os.chdir(os.getcwd())

while True:
    if reload:
        mp3_list = sorted([i for i in os.listdir(os.getcwd()) if i.endswith(".mp3")], key=os.path.getctime)

    userCommand = input().lower().split(" ")
    match userCommand[0]:
        case "h" | "help":
            reload = False
            print(modetext)

        case "ls":
            reload = False
            listit(mp3_list)
            sleep(round(len(mp3_list)/5, 0))

        case "rm":
            reload = True
            for i in mp3_list:
                os.remove(i)
                print(i, "removed.")
            try:
                if userCommand[1] == "-rf" and userCommand[2] == "--no-preserve-root":
                    print("This isnt linux but okay, deleted all mp3s")
            except IndexError:
                print("All mp3s removed")
            sleep(3)

        case "download":
            reload = True
            opts = {
                "outputmpl": settings["InitMp3Dir"] + "%(title)s.%(ext)s",
                "cookiefile": settings["Cookies"],
                'ffmpeg_location': 'bin',
                'format': "bestaudio/best",
                'no_warnings': True,
                'extract_flat': False,
                'postprocessors': [
                    {
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    },
                    # {
                    #     'key': "EmbedMetadata",
                    # },
                ],
                'postprocessor_args': [
                    '-fflags', '+genpts',
                ],
                "verbse": True,
            }
            link = input("Album link:")
            link.replace("music", "www")
            with YoutubeDL(opts) as ydl:
                ydl.download(link)

        case "rename":
            reload = True
            if not hasfiles(mp3_list): continue
            clear_con()
            replace_old = []
            replace_new = []
            while True:
                replace_old.append(input("What part of the file name to replace? ( '' to finish )"))
                if replace_old[-1] == "" and len(replace_old) == 1:
                    print("You cant exit without writing anthing!")
                    replace_old.pop(-1)
                elif replace_old[-1] == "":
                    replace_old.pop(-1)
                    break
                else:
                    continue
            for r in range(len(replace_old)):
                add = input(f"What to replace '{replace_old[r]}' with?")
                replace_new.append(add)

            clear_con()
            print("Setup done, your info:")
            print("[replace_old, replace_new]")
            for i in range(len(replace_old)):
                print([replace_old[i], replace_new[i]], "\n")

            if input("Proceed? (n to cancel)") == "n":
                continue

            clear_con()

            for i in range(len(mp3_list)):
                for rem in range(len(replace_old)):
                    mp3_list[i] = rename_mp3(mp3_list[i], replace_old[rem], replace_new[rem])
                    print(f"{i + 1}/{len(mp3_list)} renamed ({int((i + 1) / len(mp3_list) * 100)}%)")

        case "randrem":
            reload = True
            if input("Remove gibberish letters between [ and ] ? ( n to cancel )") != "n":
                for i in range(len(mp3_list)):
                    delettered = ""
                    random_letters = False
                    for letter in mp3_list[i]:

                        if letter == "[" or random_letters:
                            random_letters = True
                            delettered += letter

                        if letter == "]":
                            random_letters = False
                            break
                    print(delettered)
                    mp3_list[i] = rename_mp3(mp3_list[i], delettered, "")
                    mp3_list[i] = rename_mp3(mp3_list[i], " .mp3", ".mp3")
            else:
                pass

        case "meta":
            reload = False
            if not hasfiles(mp3_list): continue
            listit(mp3_list)
            artist_set = input("Artist:")
            album_set = input("Album:")
            release_set = input("Release year:")

            skip_over = []
            while True:
                add = input("Skip over tracks while numerating? ( enter nothing to cancel/finish )")
                if add == "" and len(skip_over) >= 1:
                    break
                elif add == '' and len(skip_over) < 1:
                    break
                elif not isint(add):
                    print("Track to skip needs to be an integer!")
                else:
                    skip_over.append(int(add))
                    print(f"Current skip list: {skip_over}")
            # tracklist = [tracknum for tracknum in range(len(mp3_list)) if tracknum+1 not in skip_over]

            tracklist = []
            # print(list(range(len(mp3_list))))
            for tracknum in range(len(mp3_list) + len(skip_over)):
                if tracknum + 1 not in skip_over:
                    tracklist.append(tracknum + 1)
            while len(tracklist) < len(mp3_list):
                tracklist.append(tracklist[-1] + 1)
            for i in range(len(mp3_list)):
                mtgn = ID3(mp3_list[i])
                mtgn.delete()
                mtgn.save()

                song = eyed3.load(mp3_list[i])
                song.tag.title = mp3_list[i].replace('.mp3', '')
                song.tag.artist, song.tag.album_artist = artist_set, artist_set
                song.tag.album = album_set
                song.tag.release_date, song.tag.original_release_date = release_set, release_set
                song.tag.track_num = tracklist[i]
                song.tag.save()

        case "tag":
            reload = True
            if not hasfiles(mp3_list): continue
            albname = eyed3.load(mp3_list[0]).tag.album.replace("/", " ").replace("_", " ").split(" ")
            albtag = input("Override albtag? ( input other than " " or 'n' becomes the album tag )")
            if albtag == "n" or albtag == "":
                albtag = "("
                for i in albname:
                    if len(albname) != 1:
                        albtag += albname[albname.index(i)][0].capitalize()
                    else:
                        albtag += f"{albname[0]}"
                        break
                albtag += ")"
            else:
                pass
            print(albtag)

            for i in range(len(mp3_list)):
                os.rename(mp3_list[i], f"{mp3_list[i][:-4]} {albtag}.mp3")

            print("Successfully album tagged!")
            sleep(2)

        case "place":
            reload = True
            if not hasfiles(mp3_list): continue
            for i in mp3_list:
                song = eyed3.load(i)
                to_where = settings["Mp3s"] + song.tag.artist + "/" + song.tag.album
                os.makedirs(to_where, exist_ok=True)
                shutil.copy2(i, to_where)
                shutil.move(i, settings["Temporary"])
                print("Moved " + i + "...")
            print("Successfully moved all mp3s!")
            sleep(2)

        case "exit":
            print("shoutout for using my program yo its public now yo")
            sleep(1)
            break

        case _:
            reload = False
            print("No such command! Use 'h' or 'help' to see all usable commands!")
            sleep(2)

    clear_con()
