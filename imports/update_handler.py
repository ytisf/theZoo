#!/usr/bin/env python

	# Malware DB - the most awesome free malware database on the air
	# Copyright (C) 2014, Yuval Nativ, Lahad Ludar, 5Fingers

	# This program is free software: you can redistribute it and/or modify
	# it under the terms of the GNU General Public License as published by
	# the Free Software Foundation, either version 3 of the License, or
	#(at your option) any later version.

	# This program is distributed in the hope that it will be useful,
	# but WITHOUT ANY WARRANTY; without even the implied warranty of
	# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
	# GNU General Public License for more details.

	# You should have received a copy of the GNU General Public License
	# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import sys
import os
import tempfile
import shutil

# Python 3 only (Python 2 branch removed)
from urllib.request import urlopen

from imports import globals
from imports import db_handler
from imports.colors import *


class Updater:

	def __init__(self):
		self.db = db_handler.DBHandler()

	def get_maldb_ver(self):
		'''
		Get current malwareDB version and see if we need an update
		'''
		try:
			with open(globals.vars.maldb_ver_file) as f:
				return f.read()
		except IOError:
			print(
				"No malware DB version file found.\nPlease try to git clone the repository again.\n")
			return 0

	def update_db(self, curr_db_version):
		'''
		Update the database from GitHub. Downloads to a temp file first
		and only replaces the live DB on success. Returns True on success,
		False on failure (or when already up-to-date).
		'''
		if globals.vars.DEBUG_LEVEL == 1:
			print(locals())
		response = urlopen(
			globals.vars.giturl_dl + globals.vars.ver_repo_path)
		new_maldb_ver = response.read().decode("utf-8").strip()
		if new_maldb_ver == curr_db_version:
			print(green('[+]') + " theZoo is up to date.\n" + green('[+]') + " You are at " + new_maldb_ver + " which is the latest version.")
			return

		print(red('[+]') + " A newer version is available: " + new_maldb_ver + "!")
		print(red('[+]') + " Updating...")

		# Download next to the live DB so the final swap stays on one filesystem
		tmp_path = None
		try:
			tmp_fd, tmp_path = tempfile.mkstemp(
				dir=os.path.dirname(globals.vars.db_path), suffix='.db.tmp')
			os.close(tmp_fd)

			if not self.download_from_repo(globals.vars.db_repo_path, tmp_file=tmp_path):
				print(red('[!]') + " Download failed. Keeping existing DB.")
				return False

			if os.path.exists(globals.vars.db_path):
				shutil.copymode(globals.vars.db_path, tmp_path)

			# Close first so SQLite flushes its WAL into the old file
			self.db.close_connection()
			# os.replace is atomic: the live DB is never absent
			os.replace(tmp_path, globals.vars.db_path)

			with open(globals.vars.maldb_ver_file, 'w') as f:
				f.write(new_maldb_ver)

			return True

		except Exception as e:
			print(red('[!]') + " Update failed ({0}). Keeping existing DB.".format(e))
			return False
		finally:
			if tmp_path and os.path.exists(tmp_path):
				os.remove(tmp_path)
			self.db.renew_connection()

	def get_malware(self, id):

		# get mal location

		loc = self.db.query("SELECT LOCATION FROM MALWARES WHERE ID=?", id)[0][0]

		# get from git
		if self.download_from_repo(loc, '.zip') is False:
			return False
		if self.download_from_repo(loc, '.pass') is False:
			return False
		if self.download_from_repo(loc, '.md5') is False:
			return False
		# Older samples only ship a SHA1 (.sha) file
		if (self.download_from_repo(loc, '.sha256') is False
				and self.download_from_repo(loc, '.sha') is False):
			return False
		print(bold(green("[+]")) + " Successfully downloaded a new friend.\n")

	def download_from_repo(self, filepath, suffix='', tmp_file=None):
		if globals.vars.DEBUG_LEVEL == 1:
			print(locals())

		file_name = filepath.rsplit('/')[-1] + suffix

		# Dirty way to check if we're downloading a malware

		if suffix != '':
			url = globals.vars.giturl_dl + filepath + '/' + file_name
		else:
			url = globals.vars.giturl_dl + filepath
		try:
			u = urlopen(url)
		except:
			print(bold(red("[!]")) + " Probably path name in git vs. sqlite does not match.")
			print(bold(red("[!]")) + " Please try and go to %s or report the malware ID so we can fix it." % url)
			return False

		# Write to tmp_file (caller-chosen) instead of hardcoded CWD filename
		dst = tmp_file if tmp_file else file_name

		f = open(dst, 'wb')
		meta = u.info()
		file_size = int(meta.get("Content-Length", 0))
		print("Downloading: %s Bytes: %s" % (file_name, file_size))
		file_size_dl = 0
		block_sz = 8192
		while True:
			buffer = u.read(block_sz)
			if not buffer:
				break
			file_size_dl += len(buffer)
			f.write(buffer)
			status = r"%10d  [%3.2f%%]" % (
				file_size_dl, file_size_dl * 100. / file_size) if file_size else r"%10d" % file_size_dl
			status = status + chr(8) * (len(status) + 1)
			sys.stdout.write('\r' + status)
		f.close()
		print("\n")
		if file_size_dl < file_size:
			print(bold(red("[!]")) + " Download was cut short.")
			return False
		return True
