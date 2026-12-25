"""Build the <Character>/MomoCall pages: a student's voice messages, each with its text and one recording, joined from its lines' clips as the game plays them.

python voice_mail.py -data_audio C:/blue_archive_data/datamine/blue_archive/Audio [-character_id ID ...] [-character_wikiname NAME ...] [-outdir DIR] [-ffmpeg PATH] [-wiki LOGIN PASSWORD] [-force_upload] [-update_files]
"""
import os
import sys
import shutil
import struct
import subprocess
import traceback
import wave

import numpy as np
from jinja2 import Environment, FileSystemLoader

import dialog
import wiki
from classes.Character import Character
from classes.Dialog import Dialog
from shared.functions import hashkey


NOISE_CLIP = 'SFX_ScenarioEffect/VoiceMail_SoundEffect_01.wav' #opens every recording
SAMPLE_RATE = 44100 #of the lines' clips, the noise clip is half rate
LINE_GAP = 0.5      #seconds of silence between two lines
VORBIS_QUALITY = 8


def generate() -> list[str]:
    env = Environment(loader=FileSystemLoader(os.path.dirname(__file__)))
    env.filters['html'] = Dialog.html
    template = env.get_template('templates/template_voice_mail.txt')
    os.makedirs(os.path.join(dialog.args['outdir'], 'voice_mail'), exist_ok=True)

    failed = []
    for character in dialog.selected_characters():
        if character.id not in dialog.data.voice_mail: continue
        try:
            export_character(character, template)
        except Exception as err:
            print(f"ERROR - export of [{character.id}] {character.wiki_name} failed: {err}")
            traceback.print_exc()
            failed.append(f"[{character.id}] {character.wiki_name}")

    if failed: print(f"ERROR - {len(failed)} characters failed to export: {', '.join(failed)}")
    return failed


def export_character(character:Character, template):
    """Join the recordings of a character's messages, build the page, and publish them."""
    args, data = dialog.args, dialog.data
    outdir = os.path.abspath(os.path.join(args['outdir'], 'voice_mail'))
    print(f"===== [{character.id}] {character.wiki_name} =====")

    lines = get_message_lines(character)
    dialog.apply_dialog_aux(lines, data.voice_mail_aux.get(character.id, {}))

    for mail, line in zip(data.voice_mail[character.id], lines):
        clip = line.clips[0]
        clip.file = os.path.join(outdir, clip.wiki_name)
        duration = join_recording(clip_paths(mail), clip.file + dialog.AUDIO_EXTENSION)
        if duration != mail['GroupDuration']: print(f"WARNING - {clip.wiki_name} is {duration} ms long, {mail['GroupDuration']} ms in the game")

    wikitext = template.render(character=character, lines=lines)
    with open(os.path.join(outdir, f"{character.wiki_name}.txt"), 'w', encoding="utf8") as f:
        f.write(wikitext)

    if wiki.site is not None:
        page_list = wiki.page_prefix_list(f"{character.wiki_name}_Voicemail_")
        for line in lines: dialog.process_files(character, line, page_list)

        wikipath = f"{character.wiki_name}/MomoCall"
        if not wiki.page_exists(wikipath, wikitext):
            print(f'Publishing {wikipath}')
            wiki.publish(wikipath, wikitext, 'Generated character MomoCall page')


def get_message_lines(character:Character) -> list[Dialog]:
    """Build a line for each of the character's messages from the game data. Its only clip is the message's joined recording."""
    lines = []
    for mail in dialog.data.voice_mail.get(character.id, []):
        #named as the clips it is joined from, without their number: Hihumi_Voicemail_Normal_1 of Hihumi_Voicemail_Normal_1_01, _02, ...
        recording = clip_paths(mail)[0].rsplit('_', 1)[0]
        localize_jp, localize_en = (Dialog.join_localization(*[x[field] for x in content_rows(mail)]) for field in ('LocalizeJP', 'LocalizeEN'))

        line = Dialog.construct_standard(character, recording, '', localize_jp, localize_en, dialog_category = 'VoiceMail')
        line.unlock_favor_rank = mail['UnlockFavorLevel']
        lines.append(line)
    return lines


def content_rows(mail:dict) -> list[dict]:
    """The lines of a message, in order."""
    return [x for x in dialog.data.voice_mail_content if x['VoiceMailId'] == mail['VoiceMailId']]


def clip_paths(mail:dict) -> list[str]:
    """The clip of each line of a message."""
    return [dialog.data.voice[hashkey(x['VoiceId'])]['Path'][0] for x in content_rows(mail)]


def join_recording(paths:list[str], output:str) -> int:
    """Write a message's recording: the noise clip, then the lines with silence between them. Returns its length in ms."""
    parts = [noise_samples()]
    for path in paths: parts += [line_samples(path), np.zeros(int(SAMPLE_RATE * LINE_GAP))]
    recording = np.concatenate(parts[:-1]).astype(np.float32)

    #bitexact, so that joining the same clips again gives the same file
    subprocess.run([dialog.args['ffmpeg'], '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SAMPLE_RATE), '-ac', '1', '-i', '-',
                    '-c:a', 'libvorbis', '-q:a', str(VORBIS_QUALITY), '-fflags', '+bitexact', '-flags:a', '+bitexact', output], input=recording.tobytes(), check=True)
    return round(len(recording) / SAMPLE_RATE * 1000)


def noise_samples() -> np.ndarray:
    """Load the noise clip, upsampled to the lines' sample rate by linear interpolation."""
    with wave.open(os.path.join(dialog.args['data_audio'], NOISE_CLIP)) as f: samples = np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768
    return np.interp(np.arange(2 * len(samples)) / 2, np.arange(len(samples)), samples)


def line_samples(path:str) -> np.ndarray:
    """Decode a line's clip, padded with silence to the length stored in its file. The game uses that length, and a clip can decode slightly shorter."""
    resolved = dialog.resolve_audio_path(path)
    if resolved is None: raise FileNotFoundError(f"{path}{dialog.AUDIO_EXTENSION} is missing from the audio directory")
    file = dialog.audio_file(resolved)

    with open(file, 'rb') as f: data = f.read()
    length = struct.unpack_from('<q', data, data.rindex(b'OggS') + 6)[0] #in samples, from the header of the last Ogg page

    decoded = subprocess.run([dialog.args['ffmpeg'], '-nostdin', '-v', 'error', '-i', file, '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout
    samples = np.frombuffer(decoded, np.float32)
    return np.pad(samples, (0, length - len(samples)))


def main():
    parser = dialog.argument_parser()
    parser.add_argument('-outdir',          metavar='DIR', default='out', help='Output directory')
    parser.add_argument('-ffmpeg',          metavar='PATH', default='C:/Utilities/ffmpeg/bin/ffmpeg.exe', help='ffmpeg executable, used to join the recordings')
    parser.add_argument('-update_files',    action='store_true', help='Check audio file wikitext and update it')
    parser.add_argument('-force_upload',    action='store_true', help='Try reuploading files even if one already exists.')

    args = vars(parser.parse_args())
    if shutil.which(args['ffmpeg']) is None: parser.error(f"ffmpeg not found at {args['ffmpeg']}")

    dialog.init(args)
    if generate(): sys.exit(1)


if __name__ == '__main__':
    main()
