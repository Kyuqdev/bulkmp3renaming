import os, eyed3, shutil, json, subprocess
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError
from mutagen.id3 import ID3
from sys import executable
from time import sleep


def update_deno():
    subprocess.run(
        [
            executable,
            "-m",
            "pip",
            "install",
            "-U",
            "yt-dlp[default,deno]"
        ],
        check=True,
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )


def mp3_file_type(type_f) -> bool:
    if type_f != ".mp3":
        print(f"This command doesnt work with {type_f} extension!")
        sleep(1)
        return False
    return True


def rename_mp3(mp3file, replaced, replacement) -> str:
    newfile = mp3file.replace(replaced, replacement)
    os.rename(mp3file, newfile)
    return newfile


def clear_con() -> None:
    os.system('cls' if os.name == 'nt' else 'clear')


def has_files(a) -> bool:
    if len(a) > 0:
        return True
    else:
        input("This command requires files to be present!")
        sleep(1)
        return False


def is_int(element: any) -> bool:
    if element is None:
        return False
    try:
        int(element)
        return True
    except ValueError:
        return False


def list_it(x) -> None:
    if len(x) != 0:
        for i in range(len(x)):
            print(i+1, x[i])
    else:
        print("List is empty!")
        sleep(1)


file_list = []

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

type_of_files = ".mp3"

modetext = f"""Console commands:
            h | help - shows this command list
            ls - list {type_of_files} files
            rm - remove all {type_of_files} files
            download - downloads a yt playlist with a link;
            rename - replaces parts of file names with other parts;
            randrem - removes random letters from the file names;
            meta - accesses metadata of {type_of_files} files;
            tag - adds shortened album name tag to the {type_of_files} name;
            place - puts music into folders set in 'path.json';
            filetype - changes the file type that you want to process (experimental and only works with randrem rn);
            exit | quit - exits the program
            """

os.chdir(os.getcwd())


def reload() -> None:
    global file_list
    file_list = sorted([i for i in os.listdir(os.getcwd()) if i.endswith(type_of_files)], key=os.path.getctime)


while True:
    userCommand = input().split(" ")
    userCommand[0] = userCommand[0].lower()
    match userCommand[0]:
        case "h" | "help":
            print(modetext)
            print("Press any key to continue")
            input()

        case "ls":
            reload()
            list_it(file_list)
            sleep(round(len(file_list)/2, 0))

        case "rm":
            reload()

            if "-rf --no-preserve-root" in userCommand:
                rm_text = f"This isn't a linux terminal but okay, deleted all {type_of_files}"
            elif "-1kb" in userCommand:
                rm_text = f"Removed < 2 bit {type_of_files} files"
            else:
                rm_text = f"All {type_of_files} files removed"

            if len(userCommand) == 1:
                for i in file_list:
                    os.remove(i)
                    print(i, "removed.")
            else:
                match userCommand[1]:
                    case "-1kb":
                        for i in file_list:
                            if os.path.getsize(i) < 2000:
                                os.remove(i)
                                print(i, "removed.")
            print(rm_text)
            sleep(2)

        case "download":
            reload()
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
            if len(userCommand) == 1:
                link = input("Album link:")
            else:
                print(userCommand[1])
                link = userCommand[1]

            with YoutubeDL(opts) as ydl:
                try:
                    ydl.download(link)
                    clear_con()
                    print("Successfully downloaded!")
                    sleep(1)
                except DownloadError as e:
                    print("Something went wrong: ", e)
                    print("This may be an error of outdated deno or yt-dlp")
                    if input("Update yt-dlp and deno? (y/n)").lower() == "y":
                        update_deno()
                        print("Successfully updated deno!")
                        sleep(1)
                    else:
                        print("okay fix it by yourself smartass")
                        sleep(1)

        case "rename":
            reload()
            if not has_files(file_list): continue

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

            for i in range(len(file_list)):
                for rem in range(len(replace_old)):
                    file_list[i] = rename_mp3(file_list[i], replace_old[rem], replace_new[rem])
                    print(f"{i + 1}/{len(file_list)} renamed ({int((i + 1) / len(file_list) * 100)}%)")
            print("Successfully renamed!")
            sleep(1)

        case "randrem":
            reload()

            if input("Remove gibberish letters between [ and ] ? ( n to cancel )") != "n":
                for i in range(len(file_list)):
                    delettered = ""
                    random_letters = False
                    for letter in file_list[i]:

                        if letter == "[" or random_letters:
                            random_letters = True
                            delettered += letter

                        if letter == "]":
                            random_letters = False
                            break
                    print(delettered)
                    file_list[i] = rename_mp3(file_list[i], delettered, "")
                    file_list[i] = rename_mp3(file_list[i], " " + type_of_files, type_of_files)
                print("Successfully randrem-ed!")
                sleep(1)

        case "meta":
            reload()
            if not has_files(file_list): continue
            if not mp3_file_type(type_of_files): continue

            list_it(file_list)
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
                elif not is_int(add):
                    print("Track to skip needs to be an integer!")
                else:
                    skip_over.append(int(add))
                    print(f"Current skip list: {skip_over}")
            # tracklist = [tracknum for tracknum in range(len(file_list)) if tracknum+1 not in skip_over]

            tracklist = []
            # print(list(range(len(file_list))))
            for tracknum in range(len(file_list) + len(skip_over)):
                if tracknum + 1 not in skip_over:
                    tracklist.append(tracknum + 1)
            while len(tracklist) < len(file_list):
                tracklist.append(tracklist[-1] + 1)
            for i in range(len(file_list)):
                mtgn = ID3(file_list[i])
                mtgn.delete()
                mtgn.save()

                song = eyed3.load(file_list[i])
                song.tag.title = file_list[i].replace('.mp3', '')
                song.tag.artist, song.tag.album_artist = artist_set, artist_set
                song.tag.album = album_set
                song.tag.release_date, song.tag.original_release_date = release_set, release_set
                song.tag.track_num = tracklist[i]
                song.tag.save()
            print("Successfully added metadata!")
            sleep(1)

        case "tag":
            reload()
            if not has_files(file_list): continue
            if not mp3_file_type(type_of_files): continue

            albname = eyed3.load(file_list[0]).tag.album.replace("/", " ").replace("_", " ").split(" ")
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

            for i in range(len(file_list)):
                os.rename(file_list[i], f"{file_list[i][:-4]} {albtag}.mp3")

            print("Successfully album tagged!")
            sleep(1)

        case "place":
            reload()
            if not has_files(file_list): continue

            for i in file_list:
                song = eyed3.load(i)
                if song.tag.artist:
                    songart = song.tag.artist
                    songalb = song.tag.album

                    for f in ["|", "/", "\\", ">", "<", '"', ":", "?", "*"]:
                        if f in songart:
                            songart = songart.replace(f, "")
                        if f in songalb:
                            songalb = songalb.replace(f, "")

                    to_where = settings["Mp3s"] + songart + "/" + songalb
                    os.makedirs(to_where, exist_ok=True)
                    shutil.copy2(i, to_where)
                    shutil.move(i, settings["Temporary"])
                else:
                    print("Moving file to sending folder only, the song doesnt have metadata!")
                    shutil.move(i, settings["Temporary"])

                print("Moved " + i + "...")
            print("Successfully moved all mp3s!")
            sleep(2)

        case "filetype":
            if len(userCommand) == 1:
                type_of_files = input("What new filetype to set? (ex: '.mp3', '.webm', 'mp4'")
            else:
                type_of_files = userCommand[1]
            print("Filetype changed successfully to " + type_of_files)
            reload()
            sleep(1)

        case "exit" | "quit":
            print("shoutout for using my program yo its public now yo")
            sleep(2)
            break

        case _:
            print(f"{userCommand} isn't a valid command! Use 'h' or 'help' to see all usable commands.")
            sleep(2)

    clear_con()
