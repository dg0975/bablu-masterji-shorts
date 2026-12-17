"""Post a Reel to Instagram and/or Facebook with Meta's own Graph API (no Windsor), or check the Meta token.

Run by .github/workflows/meta-post.yml for every new posts/<name>.json on main. Secrets (never printed):
  META_USER_TOKEN  long-lived user token (Graph API Explorer, "Extend Access Token"), required
  META_PAGE_TOKEN  optional never-expiring Page token; used instead of the one derived from META_USER_TOKEN
posts/<name>.json:
  {"check": true}                                   -> only check the token, Page, Instagram link and permissions
  {"delete_facebook_video": "<video id>"}           -> delete one Facebook Reel/video of the Page (owner request only)
  {"insights": true, "limit": 10}                   -> read-only: latest Instagram media with views, reach, skip rate, watch time
  {"ig_comments": true, "days": 3}                  -> read-only: viewers' comments on our Instagram media (engagement run)
  {"ig_replies": [{"comment_id": "...", "message": "..."}]}  -> reply under those comments as our account (max 25)
  {"video_url": "https://...mp4", "targets": ["instagram", "facebook"],   ("facebook_video" instead of "facebook" for
   videos over 90 s: a normal Page video, optional "fb_title"; the Reels API only takes 3-90 s)
   "caption": "...", "first_comment": "...", "cover_url": "https://...jpg" (optional),
   "fb_description": "..." (optional, defaults to caption)}
Writes status/<name>.json (ok, ids, links or error) into ./metaout for the `meta` branch.
Owner, 14 Dec 2026: Windsor's free trial is ending, so Instagram (and Facebook) posting moves to Meta's API.
"""
import calendar, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

V = os.environ.get('META_API_VERSION', 'v27.0')
G = f'https://graph.facebook.com/{V}'
PAGE_NAME = os.environ.get('META_PAGE_NAME', 'Bablu Masterji').lower()


class MetaError(Exception):
    pass


def call(method, url, params=None, headers=None, timeout=120):
    data = None
    params = dict(params or {})
    if method in ('GET', 'DELETE'):
        url = url + ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get('error', {})
            msg = f"{err.get('type','')} {err.get('code','')}/{err.get('error_subcode','')}: {err.get('message','')}"
        except Exception:
            msg = f'HTTP {e.code}'
        raise MetaError(msg.strip()) from None


def find_page(user_token):
    pages = call('GET', f'{G}/me/accounts', {'fields': 'id,name,access_token,instagram_business_account{id,username}',
                                             'access_token': user_token}).get('data', [])
    if not pages:                            # new Pages experience: /me/accounts can be empty, ask the granted Page ids
        d = call('GET', f'{G}/debug_token', {'input_token': user_token, 'access_token': user_token}).get('data', {})
        ids = {i for g in d.get('granular_scopes', []) if g.get('scope', '').startswith('pages_') for i in g.get('target_ids', [])}
        for pid in ids:
            try:
                pages.append(call('GET', f'{G}/{pid}', {'fields': 'id,name,access_token,instagram_business_account{id,username}',
                                                        'access_token': user_token}))
            except MetaError as e:
                print(f'page {pid}: {e}')
    if not pages:
        raise MetaError('no Facebook Page visible to this token (was the Page ticked when the token was made?)')
    pick = [p for p in pages if p.get('name', '').lower() == PAGE_NAME] or \
           [p for p in pages if p.get('instagram_business_account')] or pages
    return pick[0]


def token_info(token):
    try:
        d = call('GET', f'{G}/debug_token', {'input_token': token, 'access_token': token}).get('data', {})
        exp = d.get('expires_at') or 0
        return {'type': d.get('type'), 'expires': 'never' if exp == 0 else time.strftime('%Y-%m-%d', time.gmtime(exp)),
                'valid': d.get('is_valid'), 'scopes': d.get('scopes', []),
                'granular': [(g.get('scope'), len(g.get('target_ids', []))) for g in d.get('granular_scopes', [])]}
    except MetaError as e:
        return {'error': str(e)}


def ig_reel(ig_id, tok, job):
    p = {'media_type': 'REELS', 'video_url': job['video_url'], 'caption': job.get('caption', ''),
         'share_to_feed': 'true', 'access_token': tok}
    if job.get('cover_url'):
        p['cover_url'] = job['cover_url']
    cid = call('POST', f'{G}/{ig_id}/media', p)['id']
    for _ in range(90):                      # up to ~15 min for Instagram to fetch and process the video
        st = call('GET', f'{G}/{cid}', {'fields': 'status_code,status', 'access_token': tok})
        if st.get('status_code') == 'FINISHED':
            break
        if st.get('status_code') in ('ERROR', 'EXPIRED'):
            raise MetaError(f"Instagram could not process the video: {st.get('status', st.get('status_code'))}")
        time.sleep(10)
    else:
        raise MetaError('Instagram processing timed out after 15 minutes')
    mid = call('POST', f'{G}/{ig_id}/media_publish', {'creation_id': cid, 'access_token': tok})['id']
    link = call('GET', f'{G}/{mid}', {'fields': 'permalink', 'access_token': tok}).get('permalink', '')
    out = {'instagram_media_id': mid, 'instagram_url': link}
    if job.get('first_comment'):
        try:
            out['instagram_comment_id'] = call('POST', f'{G}/{mid}/comments',
                                               {'message': job['first_comment'], 'access_token': tok})['id']
        except MetaError as e:
            out['instagram_comment_error'] = str(e)
    return out


IG_METRICS = ['views', 'reach', 'reels_skip_rate', 'ig_reels_avg_watch_time', 'ig_reels_video_view_total_time',
              'likes', 'comments', 'shares', 'saved', 'total_interactions']


def ig_insights(ig_id, tok, limit=10):
    """Read-only: the latest `limit` Instagram media with their insights (no posting)."""
    media = call('GET', f'{G}/{ig_id}/media', {'fields': 'id,caption,timestamp,media_product_type,permalink,like_count,comments_count',
                                               'limit': limit, 'access_token': tok}).get('data', [])
    out = []
    for m in media:
        row = {'id': m['id'], 'time': m.get('timestamp'), 'type': m.get('media_product_type'), 'url': m.get('permalink'),
               'title': (m.get('caption') or '').split('\n')[0][:90], 'like_count': m.get('like_count'),
               'comments_count': m.get('comments_count')}
        try:
            got = call('GET', f'{G}/{m["id"]}/insights', {'metric': ','.join(IG_METRICS), 'access_token': tok}).get('data', [])
        except MetaError:                    # one unsupported metric fails the batch: ask one by one
            got = []
            for k in IG_METRICS:
                try:
                    got += call('GET', f'{G}/{m["id"]}/insights', {'metric': k, 'access_token': tok}).get('data', [])
                except MetaError as e:
                    row.setdefault('unavailable', []).append(k)
        for d in got:
            v = (d.get('values') or [{}])[0].get('value', d.get('total_value', {}).get('value'))
            row[d['name']] = v
        out.append(row)
    return out


def ig_comments(ig_id, ig_user, tok, days=3, limit=20):
    """Read-only: top-level comments (newest first) on our Instagram media from the last `days` days.
    `we_replied` is true when our own account already answered under that comment."""
    since = time.time() - days * 86400
    media = call('GET', f'{G}/{ig_id}/media', {'fields': 'id,timestamp,caption,comments_count', 'limit': limit,
                                               'access_token': tok}).get('data', [])
    out = []
    for m in media:
        if not m.get('comments_count'):
            continue
        url = f'{G}/{m["id"]}/comments'
        params = {'fields': 'id,text,username,timestamp,replies{id,username,text}', 'limit': 50, 'access_token': tok}
        while url:
            r = call('GET', url, params)
            for c in r.get('data', []):
                ts = c.get('timestamp', '')
                try:
                    t = calendar.timegm(time.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S'))
                except ValueError:
                    t = time.time()
                if t < since:
                    continue
                reps = (c.get('replies') or {}).get('data', [])
                out.append({'comment_id': c['id'], 'media_id': m['id'], 'username': c.get('username', ''),
                            'timestamp': ts, 'text': (c.get('text') or '')[:400],
                            'we_replied': any((x.get('username') or '').lower() == (ig_user or '').lower() for x in reps)})
            url = (r.get('paging') or {}).get('next')
            params = None                      # the next link already carries every parameter
    out.sort(key=lambda x: x['timestamp'], reverse=True)
    return out


def ig_replies(tok, replies, max_n=25):
    """Reply as our own account under real viewers' comments: [{"comment_id": ..., "message": ...}], at most 25."""
    done = []
    for r in replies[:max_n]:
        row = {'comment_id': str(r['comment_id'])}
        try:
            row['reply_id'] = call('POST', f'{G}/{row["comment_id"]}/replies',
                                   {'message': r['message'], 'access_token': tok}).get('id')
            row['ok'] = bool(row['reply_id'])
        except MetaError as e:
            row.update(ok=False, error=str(e)[:200])
        done.append(row)
        time.sleep(2)
    return done


def fb_reel(page_id, tok, job):
    start = call('POST', f'{G}/{page_id}/video_reels', {'upload_phase': 'start', 'access_token': tok})
    vid = start['video_id']
    up = start.get('upload_url') or f'https://rupload.facebook.com/video-upload/{V}/{vid}'
    req = urllib.request.Request(up, method='POST', data=b'',
                                 headers={'Authorization': f'OAuth {tok}', 'file_url': job['video_url']})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        raise MetaError(f'Facebook upload failed: HTTP {e.code}') from None
    call('POST', f'{G}/{page_id}/video_reels', {'upload_phase': 'finish', 'video_id': vid, 'video_state': 'PUBLISHED',
                                               'description': job.get('fb_description') or job.get('caption', ''),
                                               'access_token': tok})
    return {'facebook_video_id': vid, 'facebook_url': f'https://www.facebook.com/reel/{vid}'}


def fb_video(page_id, tok, job):
    """A normal Page video (for videos over 90 s, which the Reels API refuses); Facebook fetches it from video_url."""
    p = {'file_url': job['video_url'], 'description': job.get('fb_description') or job.get('caption', ''),
         'published': 'true', 'access_token': tok}
    if job.get('fb_title'):
        p['title'] = job['fb_title']
    r = call('POST', f'{G}/{page_id}/videos', p)
    vid = r['id']
    return {'facebook_video_id': vid, 'facebook_url': f'https://www.facebook.com/{page_id}/videos/{vid}'}


def main(path):
    name = Path(path).stem
    job = json.loads(Path(path).read_text(encoding='utf-8'))
    res = {'file': path, 'ok': False, 'time_utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}
    try:
        names = ['META_USER_TOKEN', 'IG_ACCESS_TOKEN', 'META_TOKEN']
        res['secrets_present'] = [n for n in names + ['META_PAGE_TOKEN', 'IG_USER_ID'] if os.environ.get(n, '').strip()]
        user = next((os.environ[n].strip() for n in names if os.environ.get(n, '').strip()), '')
        if not user:
            raise MetaError('no token secret found (looked for META_USER_TOKEN, IG_ACCESS_TOKEN, META_TOKEN)')
        try:
            page = find_page(user)
        except MetaError:
            res['user_token'] = token_info(user)
            raise
        tok = os.environ.get('META_PAGE_TOKEN', '').strip() or page['access_token']
        print(f"::add-mask::{page['access_token']}")
        ig = page.get('instagram_business_account') or {}
        res.update(page_id=page['id'], page_name=page['name'], instagram_id=ig.get('id'), instagram_username=ig.get('username'))
        if job.get('delete_facebook_video'):   # owner asked to take a Facebook Reel down
            vid = str(job['delete_facebook_video'])
            r = call('DELETE', f'{G}/{vid}', {'access_token': tok})
            res.update(deleted_facebook_video=vid, delete_result=r)
            res['ok'] = bool(r.get('success', r == {} or r))
        elif job.get('insights'):
            if not ig.get('id'):
                raise MetaError('Instagram is not linked to the Page')
            res['media'] = ig_insights(ig['id'], tok, int(job.get('limit', 10)))
            res['ok'] = True
        elif job.get('ig_comments') or job.get('ig_replies'):
            if not ig.get('id'):
                raise MetaError('Instagram is not linked to the Page')
            if job.get('ig_replies'):
                res['replies'] = ig_replies(tok, job['ig_replies'])
                res['ok'] = all(r.get('ok') for r in res['replies'])
            else:
                res['comments'] = ig_comments(ig['id'], ig.get('username'), tok, int(job.get('days', 3)),
                                              int(job.get('limit', 20)))
                res['ok'] = True
        elif job.get('check'):
            res['user_token'] = token_info(user)
            res['page_token'] = token_info(tok)
            res['instagram_linked'] = bool(ig.get('id'))
            igid = os.environ.get('IG_USER_ID', '').strip()
            if igid and not ig.get('id'):
                for label, t in (('user', user), ('page', tok)):
                    try:
                        r = call('GET', f'{G}/{igid}', {'fields': 'id,username', 'access_token': t})
                        res[f'ig_user_id_via_{label}_token'] = r.get('username') or 'reachable'
                    except MetaError as e:
                        res[f'ig_user_id_via_{label}_token'] = 'error: ' + str(e)[:160]
            res['ok'] = bool(ig.get('id'))
            if not ig.get('id'):
                res['error'] = 'Instagram is not linked to this Facebook Page (or was not ticked when the token was made)'
        else:
            targets = job.get('targets', ['instagram'])
            if 'instagram' in targets:
                if not ig.get('id'):
                    raise MetaError('Instagram is not linked to the Page')
                res.update(ig_reel(ig['id'], tok, job))
            if 'facebook' in targets:
                res.update(fb_reel(page['id'], tok, job))
            if 'facebook_video' in targets:            # over 90 s: a normal Page video instead of a Reel
                res.update(fb_video(page['id'], tok, job))
            res['ok'] = True
    except MetaError as e:
        res['error'] = str(e)
    except Exception as e:                    # never let a token reach the log
        res['error'] = f'{type(e).__name__}'
    out = Path('metaout/status'); out.mkdir(parents=True, exist_ok=True)
    (out / f'{name}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if 'token' not in k}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
