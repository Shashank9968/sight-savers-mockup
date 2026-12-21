<?php
defined( 'ABSPATH' ) || exit;
/**
 * Editable content: wp-admin > Sight Savers Content.
 *
 * The page markup (parts/{en,ar}/*.php) has fixed slots made by editable.py: sso_t() prints a text, sso_img() and
 * sso_alt() a photo and its description. With nothing saved every slot prints the original bytes
 * (inc/content/<group>.php), so the site looks exactly as built.
 * Phone numbers, WhatsApp, email and map links are swapped on the whole page output (sso_contact_filter), so a new
 * number reaches every button, link, text and the chat at once.
 * Saved edits live in ONE option, SSO_CONTENT_OPT (flat array: "group|id|en", "group|id|ar", "group|id|img",
 * "group|id|alt_en", "contact|wa", ...). Each field edit also stores "<key>#", a fingerprint of the original it replaced:
 * if a later theme build puts different text in that slot, the edit is ignored instead of landing on the wrong field.
 * Deleting that option = back to the original content.
 * Only text, photos and contact details are editable: no layout, classes or CSS. Text is escaped (esc_html); slots
 * that already hold inline tags (<b>, <em>, <span ...>) allow only those same tags and attributes (wp_kses).
 */

const SSO_CONTENT_OPT = 'sso_content_v3';

/** contact: key => (label, original value); groups: group => admin title. */
function sso_cd() {
	static $d = null;
	if ( null === $d ) {
		$d = require get_template_directory() . '/inc/content-defaults.php';
	}
	return $d;
}

/** Original rows of one group, loaded only when a page uses it. */
function sso_rows( $g ) {
	static $cache = array();
	if ( ! isset( $cache[ $g ] ) ) {
		$f           = get_template_directory() . '/inc/content/' . $g . '.php';
		$cache[ $g ] = isset( sso_cd()['groups'][ $g ] ) && file_exists( $f ) ? require $f : array();
	}
	return $cache[ $g ];
}

function sso_row( $g, $id ) {
	$rows = sso_rows( $g );
	return isset( $rows[ $id ] ) ? $rows[ $id ] : null;
}

function sso_saved( $fresh = false ) {
	static $s = null;
	if ( null === $s || $fresh ) {
		$s = get_option( SSO_CONTENT_OPT, null );
		if ( null === $s ) {
			$s = sso_content_migrate();
		}
		$s = is_array( $s ) ? $s : array();
	}
	return $s;
}

/**
 * First run of this version: carry over edits saved by the v2.1.3 editor (option 'sso_content') where the original
 * text is still on the site (inc/content-migrate.php). The old option is left as it was.
 */
function sso_content_migrate() {
	$old = get_option( 'sso_content', array() );
	$new = array();
	if ( is_array( $old ) && $old ) {
		$f   = get_template_directory() . '/inc/content-migrate.php';
		$map = file_exists( $f ) ? require $f : array();
		$cd  = sso_cd();
		foreach ( $old as $k => $v ) {
			$p = explode( '|', (string) $k );
			if ( 2 === count( $p ) && 'contact' === $p[0] && isset( $cd['contact'][ $p[1] ] ) ) {
				$new[ $k ] = $v;
			} elseif ( 3 === count( $p ) && isset( $map[ $p[0] . '|' . $p[1] ] ) ) {
				list( $g, $id ) = $map[ $p[0] . '|' . $p[1] ];
				$row = sso_row( $g, $id );
				if ( $row && in_array( $p[2], array( 'en', 'ar', 'img', 'alt_en', 'alt_ar' ), true ) ) {
					$new[ $g . '|' . $id . '|' . $p[2] ]       = $v;
					$new[ $g . '|' . $id . '|' . $p[2] . '#' ] = sso_h( sso_orig_of( $row, $p[2] ) );
				}
			}
		}
	}
	update_option( SSO_CONTENT_OPT, $new, true );
	return $new;
}

/* ---------- contact details ---------- */

/** Current contact value (display form), e.g. '+971 4 396 6633'. */
function sso_cv( $key ) {
	$s = sso_saved();
	$d = sso_cd()['contact'];
	if ( isset( $s[ 'contact|' . $key ] ) ) {
		return $s[ 'contact|' . $key ];
	}
	return isset( $d[ $key ] ) ? $d[ $key ][1] : '';
}

/** Original => new, for every way a changed contact value is written in the pages (text, tel:, wa.me, JSON). */
function sso_contact_pairs() {
	static $pairs = null;
	if ( null !== $pairs ) {
		return $pairs;
	}
	$pairs = array();
	foreach ( sso_cd()['contact'] as $k => $c ) {
		$v = sso_cv( $k );
		if ( $v === $c[1] ) {
			continue;
		}
		if ( '_map' === substr( $k, -4 ) ) {
			$safe                                  = str_replace( array( '"', "'", '\\', '<', '>', ' ' ), array( '%22', '%27', '%5C', '%3C', '%3E', '%20' ), $v );
			$pairs[ $c[1] ]                        = $safe;
			$pairs[ str_replace( '&', '&amp;', $c[1] ) ] = esc_attr( $safe );
		} elseif ( 'email' === $k ) {
			$pairs[ $c[1] ] = esc_html( $v );
		} else {
			$od = preg_replace( '/\D/', '', $c[1] );
			$nd = preg_replace( '/\D/', '', $v );
			$pairs[ $c[1] ]    = esc_html( $v );
			$pairs[ '+' . $od ] = '+' . $nd;
			$pairs[ $od ]       = $nd;
		}
	}
	return $pairs;
}

function sso_contact_filter( $html ) {
	$p = sso_contact_pairs();
	return $p ? strtr( $html, $p ) : $html;
}

add_action(
	'template_redirect',
	function () {
		if ( sso_contact_pairs() ) {
			ob_start( 'sso_contact_filter' );
		}
	},
	0
);

/** For assets/app.js (WhatsApp number and the store details in the booking confirmation). */
function sso_contact_js() {
	$sp = array();
	foreach ( array(
		'karama'   => array( 'karama_tel', 'wa', 'karama_map' ),
		'burjuman' => array( 'burjuman_tel', 'burjuman_mob', 'burjuman_map' ),
		'dip'      => array( 'dip_tel', 'dip_mob', 'dip_map' ),
	) as $st => $keys ) {
		$sp[ $st ] = array_map( 'sso_cv', $keys );
	}
	return array(
		'wa' => preg_replace( '/\D/', '', sso_cv( 'wa' ) ),
		'sp' => $sp,
	);
}

/* ---------- text and photo slots ---------- */

/** Short fingerprint of a row's original value; saved with each edit so an edit only shows over the text it replaced. */
function sso_h( $orig ) {
	return substr( md5( (string) $orig ), 0, 8 );
}

/** The saved edit for key $k (e.g. 'index|12|en') if it was made over the current original $orig, else null. */
function sso_edit( $k, $orig ) {
	$s = sso_saved();
	if ( ! isset( $s[ $k ] ) ) {
		return null;
	}
	return ( ! isset( $s[ $k . '#' ] ) || sso_h( $orig ) === $s[ $k . '#' ] ) ? $s[ $k ] : null;
}

/** Original value a field's edit is checked against: the text / alt bytes, or the photo file. */
function sso_orig_of( $r, $f ) {
	if ( 'img' === $f ) {
		return isset( $r['src'] ) ? $r['src'] : '';
	}
	$l = 'alt_' === substr( $f, 0, 4 ) ? substr( $f, 4 ) : $f;
	return isset( $r[ $l ] ) ? $r[ $l ] : '';
}

/** Tags and attributes found in the original slot = the only ones allowed in an edit of it. */
function sso_allowed( $orig ) {
	$a = array();
	preg_match_all( '/<([a-z0-9]+)([^>]*)>/i', (string) $orig, $m, PREG_SET_ORDER );
	foreach ( $m as $t ) {
		$tag       = strtolower( $t[1] );
		$a[ $tag ] = isset( $a[ $tag ] ) ? $a[ $tag ] : array();
		preg_match_all( '/([\w-]+)=/', $t[2], $at );
		foreach ( $at[1] as $n ) {
			if ( 0 !== stripos( $n, 'on' ) ) { // never an event handler (onclick, onerror ...)
				$a[ $tag ][ strtolower( $n ) ] = true;
			}
		}
	}
	return $a;
}

/** Text value as shown in the admin box: plain text, or the original HTML when the slot has inline tags. */
function sso_show( $orig ) {
	return false === strpos( (string) $orig, '<' ) ? html_entity_decode( (string) $orig, ENT_QUOTES | ENT_HTML5, 'UTF-8' ) : (string) $orig;
}

/** Print a text slot. */
function sso_t( $g, $id, $lang ) {
	$row = sso_row( $g, $id );
	$o   = $row && isset( $row[ $lang ] ) ? $row[ $lang ] : '';
	$v   = sso_edit( $g . '|' . $id . '|' . $lang, $o );
	if ( null !== $v ) {
		echo false === strpos( $o, '<' ) ? esc_html( $v ) : wp_kses( $v, sso_allowed( $o ) ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped here.
		return;
	}
	echo $o; // phpcs:ignore WordPress.Security.EscapeOutput -- original theme markup.
}

/** Chosen photo: 'src="…" srcset="…" sizes="…"' (escaped), or '' = print the original picture. */
function sso_img( $g, $id ) {
	$row = sso_row( $g, $id );
	$aid = (int) sso_edit( $g . '|' . $id . '|img', $row ? sso_orig_of( $row, 'img' ) : '' );
	$src = $aid ? wp_get_attachment_image_url( $aid, 'full' ) : '';
	if ( ! $src ) {
		return '';
	}
	$set = wp_get_attachment_image_srcset( $aid, 'full' );
	return 'src="' . esc_url( $src ) . '"' . ( $set ? ' srcset="' . esc_attr( $set ) . '" sizes="(max-width: 900px) 100vw, 50vw"' : '' );
}

function sso_alt( $g, $id, $lang ) {
	$row = sso_row( $g, $id );
	$o   = $row && isset( $row[ $lang ] ) ? $row[ $lang ] : '';
	$v   = sso_edit( $g . '|' . $id . '|alt_' . $lang, $o );
	echo null !== $v ? esc_attr( $v ) : $o; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped edit, or the original alt attribute bytes.
}

/**
 * Current plain text of the stores-page field whose original plain text is $orig (store names / addresses), for the
 * booking emails. Returns $orig when there is no such field or it was not edited.
 */
function sso_follow( $orig, $lang ) {
	foreach ( array( 'stores', 'stores-karama', 'stores-burjuman', 'stores-dip' ) as $g ) {
		foreach ( sso_rows( $g ) as $id => $r ) {
			if ( 't' !== $r['k'] || ! isset( $r[ $lang ] ) || trim( wp_strip_all_tags( html_entity_decode( $r[ $lang ], ENT_QUOTES | ENT_HTML5, 'UTF-8' ) ) ) !== $orig ) {
				continue;
			}
			$v = sso_edit( $g . '|' . $id . '|' . $lang, $r[ $lang ] ); // the same name can be in several fields: use the first edited one
			if ( null !== $v && '' !== trim( wp_strip_all_tags( $v ) ) ) {
				return trim( wp_strip_all_tags( $v ) );
			}
		}
	}
	return $orig;
}

/* ---------- wp-admin: Sight Savers Content ---------- */

/** Admin pages: slug => group. The first one is the menu's own page. */
function sso_admin_groups() {
	$out = array(
		'sso-content'      => 'stores',
		'sso-content-site' => 'site',
	);
	foreach ( array_keys( sso_cd()['groups'] ) as $g ) {
		if ( ! in_array( $g, $out, true ) ) {
			$out[ 'sso-content-' . $g ] = $g;
		}
	}
	return $out;
}

function sso_group_title( $g ) {
	$t = sso_cd()['groups'];
	return isset( $t[ $g ] ) ? $t[ $g ] : $g;
}

add_action(
	'admin_menu',
	function () {
		add_menu_page( 'Sight Savers Content', 'Sight Savers Content', 'edit_theme_options', 'sso-content', 'sso_admin_page', 'dashicons-edit-page', 59 );
		foreach ( sso_admin_groups() as $slug => $g ) {
			add_submenu_page( 'sso-content', sso_group_title( $g ), sso_group_title( $g ), 'edit_theme_options', $slug, 'sso_admin_page' );
		}
		add_submenu_page( 'sso-content', 'Booking emails', 'Booking emails (Customizer)', 'edit_theme_options', 'customize.php?autofocus[section]=sso_booking' );
	}
);

add_action(
	'admin_enqueue_scripts',
	function ( $hook ) {
		if ( false === strpos( $hook, 'sso-content' ) ) {
			return;
		}
		wp_enqueue_media();
		wp_add_inline_style(
			'common',
			'.sso-ct{table-layout:fixed;max-width:1400px}.sso-ct td,.sso-ct th{vertical-align:top}.sso-ct th.f{width:170px}'
			. '.sso-ct textarea,.sso-ct input[type=text],.sso-ct input[type=email],.sso-ct input[type=url]{width:100%;font-size:14px;min-height:36px}'
			. '.sso-ct textarea[dir=rtl],.sso-ct input[dir=rtl]{font-family:Tahoma,Arial,sans-serif}.sso-ct .h{color:#646970;font-size:12px;font-weight:400}'
			. '.sso-sec{margin:14px 0;background:#fff;border:1px solid #c3c4c7;max-width:1400px}.sso-sec>summary{padding:12px 14px;font-weight:600;font-size:14px;cursor:pointer}'
			. '.sso-img img{max-width:160px;max-height:110px;display:block;margin-bottom:6px;background:#f0f0f1}.sso-img .button{margin:0 6px 6px 0}.sso-ed{border-left:4px solid #2271b1}'
		);
		wp_add_inline_script(
			'media-editor',
			'jQuery(function($){$(document).on("click",".sso-pick",function(e){e.preventDefault();var c=$(this).closest(".sso-img"),f=wp.media({title:"Choose photo",library:{type:"image"},multiple:false});'
			. 'f.on("select",function(){var a=f.state().get("selection").first().toJSON();c.find("input.id").val(a.id);c.find("img").attr("src",(a.sizes&&a.sizes.medium?a.sizes.medium.url:a.url));});f.open();});'
			. '$(document).on("click",".sso-orig",function(e){e.preventDefault();var c=$(this).closest(".sso-img");c.find("input.id").val("");c.find("img").attr("src",c.data("orig"));});});'
		);
	}
);

/** Link to the page a group edits (English), for the "View page" button. */
function sso_group_url( $g ) {
	if ( 'site' === $g || 'stores' === $g ) {
		return sso_url( 'site' === $g ? 'index' : 'stores', 'en' );
	}
	foreach ( array_keys( sso_pages() ) as $id ) {
		list( $l, $k ) = explode( '/', $id, 2 );
		if ( 'en' === $l && str_replace( '/', '-', $k ) === $g ) {
			return sso_url( $k, 'en' );
		}
	}
	return home_url( '/' );
}

function sso_admin_contact_table( $s ) {
	echo '<details class="sso-sec" open><summary>Phone numbers, WhatsApp, email, map links and booking inbox (same in English and Arabic, on every page and in the chat)</summary><table class="widefat striped sso-ct"><tbody>';
	echo '<tr><th class="f">Booking inbox</th><td><input type="email" name="booking_email" value="' . esc_attr( sso_book_inbox() ) . '"><p class="h">Booking requests from the Book page and the chat (EN and AR) are emailed here. Same setting as Appearance &gt; Customize &gt; Booking emails.</p></td></tr>';
	foreach ( sso_cd()['contact'] as $k => $c ) {
		$ed = isset( $s[ 'contact|' . $k ] );
		echo '<tr' . ( $ed ? ' class="sso-ed"' : '' ) . '><th class="f">' . esc_html( $c[0] ) . '</th><td><input type="' . ( '_map' === substr( $k, -4 ) ? 'url' : 'text' ) . '" dir="ltr" name="contact[' . esc_attr( $k ) . ']" value="' . esc_attr( sso_cv( $k ) ) . '"><p class="h">Original: ' . esc_html( $c[1] ) . '</p></td></tr>';
	}
	echo '</tbody></table></details>';
}

function sso_admin_row( $g, $id, $r, $s ) {
	$base = $g . '|' . $id . '|';
	$cur  = array();
	foreach ( array( 'en', 'ar', 'img', 'alt_en', 'alt_ar' ) as $f ) {
		$v = sso_edit( $base . $f, sso_orig_of( $r, $f ) );
		if ( null !== $v ) {
			$cur[ $f ] = $v;
		}
	}
	$ed = (bool) $cur;
	echo '<tr' . ( $ed ? ' class="sso-ed"' : '' ) . '><th class="f">' . esc_html( $r['l'] ) . '</th>';
	if ( 'i' === $r['k'] ) {
		$aid  = isset( $cur['img'] ) ? (int) $cur['img'] : 0;
		$orig = sso_asset( preg_replace( '#^assets/#', '', $r['src'] ) );
		$pic  = $aid ? wp_get_attachment_image_url( $aid, 'medium' ) : $orig;
		$alt  = function ( $l ) use ( $cur, $r ) {
			return isset( $cur[ 'alt_' . $l ] ) ? $cur[ 'alt_' . $l ] : html_entity_decode( isset( $r[ $l ] ) ? $r[ $l ] : '', ENT_QUOTES | ENT_HTML5, 'UTF-8' );
		};
		echo '<td colspan="2"><div class="sso-img" data-orig="' . esc_url( $orig ) . '"><img src="' . esc_url( $pic ? $pic : $orig ) . '" alt="">'
			. '<input type="hidden" class="id" name="f[' . (int) $id . '][img]" value="' . ( $aid ? (int) $aid : '' ) . '">'
			. '<button type="button" class="button sso-pick">Choose photo</button><button type="button" class="button sso-orig">Use original photo</button>'
			. '<p class="h">The photo is shown in the same frame and size as the original. Pick a photo with a similar shape.</p>'
			. '<table style="width:100%"><tr><td>Description for screen readers (English)<input type="text" name="f[' . (int) $id . '][alt_en]" value="' . esc_attr( $alt( 'en' ) ) . '"' . ( isset( $r['en'] ) ? '' : ' disabled' ) . '></td>'
			. '<td dir="rtl">الوصف (العربية)<input type="text" dir="rtl" lang="ar" name="f[' . (int) $id . '][alt_ar]" value="' . esc_attr( $alt( 'ar' ) ) . '"' . ( isset( $r['ar'] ) ? '' : ' disabled' ) . '></td></tr></table></div></td>';
	} else {
		foreach ( array( 'en', 'ar' ) as $l ) {
			if ( ! isset( $r[ $l ] ) ) {
				echo '<td class="h">' . ( 'en' === $l ? 'Arabic page only' : 'English page only' ) . '</td>';
				continue;
			}
			$v    = isset( $cur[ $l ] ) ? $cur[ $l ] : sso_show( $r[ $l ] );
			$rows = max( 1, min( 8, (int) ceil( mb_strlen( $v ) / 70 ) ) );
			echo '<td><textarea name="f[' . (int) $id . '][' . $l . ']" rows="' . (int) $rows . '"' . ( 'ar' === $l ? ' dir="rtl" lang="ar"' : '' ) . '>' . esc_textarea( $v ) . '</textarea></td>';
		}
	}
	echo '</tr>';
}

function sso_admin_page() {
	if ( ! current_user_can( 'edit_theme_options' ) ) {
		return;
	}
	$slug = isset( $_GET['page'] ) ? sanitize_key( wp_unslash( $_GET['page'] ) ) : 'sso-content'; // phpcs:ignore WordPress.Security.NonceVerification
	$all  = sso_admin_groups();
	$g    = isset( $all[ $slug ] ) ? $all[ $slug ] : 'stores';
	$s    = sso_saved();
	echo '<div class="wrap"><h1>Sight Savers Content: ' . esc_html( sso_group_title( $g ) ) . ' <a class="page-title-action" target="_blank" rel="noopener" href="' . esc_url( sso_group_url( $g ) ) . '">View page</a></h1>';
	if ( isset( $_GET['updated'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification
		echo '<div class="notice notice-success is-dismissible"><p>Saved. The website shows the new content now. If you use a caching plugin, clear its cache.</p></div>';
	}
	echo '<p style="max-width:900px;font-size:14px">Change the words and photos here. The page layout, colours and fonts stay as designed. '
		. 'Each box starts with the current text. To go back to the original text, empty the box and save. Fields with a blue line were changed. '
		. 'Words in &lt;angle brackets&gt; are formatting from the design (bold, a coloured word): keep them around the same words.'
		. ( 'site' === $g ? ' The header, menus and footer are the same on every page: a change here shows on all pages.' : '' ) . '</p>';
	echo '<form method="post" action="' . esc_url( admin_url( 'admin-post.php' ) ) . '">';
	wp_nonce_field( 'sso_content_' . $g );
	echo '<input type="hidden" name="action" value="sso_content_save"><input type="hidden" name="group" value="' . esc_attr( $g ) . '"><input type="hidden" name="slug" value="' . esc_attr( $slug ) . '">';
	if ( 'stores' === $g ) {
		sso_admin_contact_table( $s );
	}
	$sections = array();
	foreach ( sso_rows( $g ) as $id => $r ) {
		$sections[ $r['s'] ][ $id ] = $r;
	}
	foreach ( $sections as $sec => $rows ) {
		echo '<details class="sso-sec"' . ( 'stores' === $g ? ' open' : '' ) . '><summary>' . esc_html( $sec ) . ' <span class="h">(' . count( $rows ) . ' fields)</span></summary>';
		echo '<table class="widefat striped sso-ct"><thead><tr><th class="f">Field</th><th>English</th><th dir="rtl" lang="ar">العربية (Arabic)</th></tr></thead><tbody>';
		foreach ( $rows as $id => $r ) {
			sso_admin_row( $g, $id, $r, $s );
		}
		echo '</tbody></table></details>';
	}
	submit_button( 'Save changes' );
	echo '</form>';
	echo '<form method="post" action="' . esc_url( admin_url( 'admin-post.php' ) ) . '" onsubmit="return confirm(\'Put back all original text and photos on this screen?\')">';
	wp_nonce_field( 'sso_content_' . $g );
	echo '<input type="hidden" name="action" value="sso_content_save"><input type="hidden" name="group" value="' . esc_attr( $g ) . '"><input type="hidden" name="slug" value="' . esc_attr( $slug ) . '"><input type="hidden" name="reset" value="1">';
	submit_button( 'Restore the original content of this screen', 'secondary', 'submit', false );
	echo '</form></div>';
}

/** One posted field of a row, cleaned; '' / 0 = original content. */
function sso_clean_field( $f, $v, $r ) {
	$v = trim( str_replace( "\r\n", "\n", $v ) );
	if ( 'img' === $f ) {
		$id = absint( $v );
		return array( $id && wp_attachment_is_image( $id ) ? $id : 0, 0 );
	}
	if ( 'alt_en' === $f || 'alt_ar' === $f ) {
		$l = substr( $f, 4 );
		return array( sanitize_text_field( $v ), isset( $r[ $l ] ) ? html_entity_decode( $r[ $l ], ENT_QUOTES | ENT_HTML5, 'UTF-8' ) : '' );
	}
	$orig = isset( $r[ $f ] ) ? $r[ $f ] : '';
	if ( false === strpos( $orig, '<' ) ) {
		return array( sanitize_textarea_field( $v ), sso_show( $orig ) );
	}
	$allowed = sso_allowed( $orig );
	return array( wp_kses( $v, $allowed ), wp_kses( $orig, $allowed ) ); // both normalised the same way
}

function sso_clean_contact( $k, $v ) {
	$v = trim( $v );
	if ( '_map' === substr( $k, -4 ) ) {
		return esc_url_raw( $v, array( 'https', 'http' ) );
	}
	if ( 'email' === $k ) {
		$v = sanitize_email( $v );
		return strpbrk( $v, "'&" ) ? '' : $v; // also printed inside links and scripts as is
	}
	$v = trim( preg_replace( '/[^\d+\-\s()]/', '', $v ) );
	return preg_match( '/\d{7,}/', preg_replace( '/\D/', '', $v ) ) ? $v : ''; // a phone needs at least 7 digits
}

add_action(
	'admin_post_sso_content_save',
	function () {
		$g = isset( $_POST['group'] ) ? sanitize_key( wp_unslash( $_POST['group'] ) ) : '';
		if ( ! current_user_can( 'edit_theme_options' ) || ! isset( sso_cd()['groups'][ $g ] ) ) {
			wp_die( 'Not allowed.', 403 );
		}
		check_admin_referer( 'sso_content_' . $g );
		$s     = sso_saved( true );
		$reset = ! empty( $_POST['reset'] );
		$post  = isset( $_POST['f'] ) && is_array( $_POST['f'] ) ? wp_unslash( $_POST['f'] ) : array(); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- each field is checked below.
		foreach ( sso_rows( $g ) as $id => $r ) {
			foreach ( array( 'en', 'ar', 'img', 'alt_en', 'alt_ar' ) as $f ) {
				$k = $g . '|' . $id . '|' . $f;
				if ( $reset ) {
					unset( $s[ $k ], $s[ $k . '#' ] );
					continue;
				}
				if ( ! isset( $post[ $id ][ $f ] ) || ! is_string( $post[ $id ][ $f ] ) ) {
					continue;
				}
				list( $v, $orig ) = sso_clean_field( $f, $post[ $id ][ $f ], $r );
				if ( '' === $v || 0 === $v || $v === $orig ) { // empty or unchanged = original content (nothing stored)
					unset( $s[ $k ], $s[ $k . '#' ] );
				} else {
					$s[ $k ]       = $v;
					$s[ $k . '#' ] = sso_h( sso_orig_of( $r, $f ) );
				}
			}
		}
		if ( 'stores' === $g ) {
			$c = isset( $_POST['contact'] ) && is_array( $_POST['contact'] ) ? wp_unslash( $_POST['contact'] ) : array(); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- checked in sso_clean_contact().
			foreach ( sso_cd()['contact'] as $k => $d ) {
				if ( $reset ) {
					unset( $s[ 'contact|' . $k ] );
					continue;
				}
				if ( ! isset( $c[ $k ] ) || ! is_string( $c[ $k ] ) ) {
					continue;
				}
				$v = sso_clean_contact( $k, $c[ $k ] );
				if ( '' === $v || $v === $d[1] ) {
					unset( $s[ 'contact|' . $k ] );
				} else {
					$s[ 'contact|' . $k ] = $v;
				}
			}
			if ( ! $reset && isset( $_POST['booking_email'] ) ) { // "restore" leaves the booking inbox alone
				$e = sanitize_email( wp_unslash( $_POST['booking_email'] ) );
				if ( $e && SSO_BOOK_INBOX !== $e ) {
					set_theme_mod( 'sso_booking_email', $e );
				} elseif ( SSO_BOOK_INBOX === $e ) {
					remove_theme_mod( 'sso_booking_email' );
				}
			}
		}
		update_option( SSO_CONTENT_OPT, $s, true ); // kept even when empty: an empty array means "migration done"
		$slug = isset( $_POST['slug'] ) ? sanitize_key( wp_unslash( $_POST['slug'] ) ) : 'sso-content';
		wp_safe_redirect( admin_url( 'admin.php?page=' . $slug . '&updated=1' ) );
		exit;
	}
);
