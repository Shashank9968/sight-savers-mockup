<?php
defined( 'ABSPATH' ) || exit;
/**
 * Bookings (BD-14..16). The /book/ and /ar/book/ form posts to admin-post.php?action=sso_book (assets/app.js).
 * On submit: the booking is saved as a private "sso_booking" post (status pending), the booking inbox gets an HTML
 * email with "Confirm booking" / "Suggest another time" buttons (signed links, 14 days), and the customer gets
 * "we have received your request" in the page language. Answers JSON; the page shows success only on { success: true }.
 * The buttons open a review page (GET changes nothing); its POST button confirms (formal confirmation to the customer)
 * or suggests another time (optional team message + suggested time). WP admin > Bookings has the same actions.
 * Inbox address: Appearance > Customize > Booking emails (default info@sightsaversoptics.ae).
 */

const SSO_BOOK_INBOX = 'info@sightsaversoptics.ae';

function sso_book_inbox() {
	$to = sanitize_email( (string) get_theme_mod( 'sso_booking_email', SSO_BOOK_INBOX ) );
	return $to ? $to : SSO_BOOK_INBOX;
}

add_action(
	'customize_register',
	function ( $wp_customize ) {
		$wp_customize->add_section(
			'sso_booking',
			array(
				'title'       => 'Booking emails',
				'description' => 'Booking requests from /book/ and /ar/book/ are emailed to this address. Customers reply to it.',
			)
		);
		$wp_customize->add_setting(
			'sso_booking_email',
			array(
				'default'           => SSO_BOOK_INBOX,
				'sanitize_callback' => 'sanitize_email',
			)
		);
		$wp_customize->add_control(
			'sso_booking_email',
			array(
				'section' => 'sso_booking',
				'label'   => 'Send booking requests to',
				'type'    => 'email',
			)
		);
	}
);

/** Service and store names exactly as on the booking pages; store phone/WhatsApp as on the stores pages. */
function sso_book_data_raw() {
	return array(
		'svc'   => array(
			'eye' => array( 'Comprehensive eye test', 'فحص نظر شامل' ),
			'rta' => array( 'RTA driving licence eye test', 'فحص نظر رخصة القيادة (RTA)' ),
			'kc'  => array( 'Scleral lenses', 'العدسات السكليرالية' ),
			'myo' => array( 'Myopia control (children)', 'السيطرة على قصر النظر (للأطفال)' ),
			'ok'  => array( 'Ortho-K overnight lenses', 'عدسات Ortho-K الليلية' ),
			'lv'  => array( 'Low vision assessment', 'تقييم ضعف البصر' ),
			'vt'  => array( 'Vision therapy', 'العلاج البصري' ),
			// no longer on the form; kept so bookings saved by earlier versions still show their service
			'cl'  => array( 'Contact lens exam & fitting', 'فحص وتركيب العدسات اللاصقة' ),
			'kids' => array( 'Children’s eye test', 'فحص نظر للأطفال' ),
		),
		// en name, ar name, en address, ar address, phone, WhatsApp, Google Maps link (as on the stores pages)
		'store' => array(
			'karama'   => array( 'Al Karama', 'الكرامة', '7A Dubai Pyramids Building, 11th Street, Al Karama', '7A مبنى دبي بيراميدز، الشارع 11، الكرامة', '+971 4 396 6633', '+971 56 710 3775', 'https://www.google.com/maps/search/?api=1&query=Sight+Savers+Optics+Al+Karama+Dubai' ),
			'burjuman' => array( 'BurJuman', 'برجمان', 'Shop 1012, Level 3, next to MediPrime Pharmacy', 'محل 1012، الطابق 3، بجانب صيدلية MediPrime', '+971 4 264 3777', '+971 50 710 3674', 'https://www.google.com/maps/search/?api=1&query=Sight+Savers+Optics+BurJuman+Dubai' ),
			'dip'      => array( 'Dubai Investment Park', 'مجمع دبي للاستثمار', 'Shop R34, ground floor, European Business Centre, DIP 1, near the Metro', 'محل R34، الطابق الأرضي، مركز الأعمال الأوروبي، مجمع دبي للاستثمار 1، بالقرب من المترو', '+971 4 320 5924', '+971 50 147 2852', 'https://www.google.com/maps/search/?api=1&query=Sight+Savers+Optics+Dubai+Investment+Park+Dubai' ),
		),
		// vision care is offered only at BurJuman (booking form and chat show only BurJuman for these)
		'only'  => array( 'kc' => 'burjuman', 'ok' => 'burjuman', 'myo' => 'burjuman', 'lv' => 'burjuman', 'vt' => 'burjuman' ),
		// opening hours as on the stores pages
		'hours' => array( 'karama' => '9:30am – 10:00pm', 'burjuman' => '10:00am – 10:00pm', 'dip' => '11:00am – 9:00pm' ),
		'slots' => array( '10:00', '10:30', '11:00', '11:30', '12:00', '16:00', '16:30', '17:00', '18:00', '19:00', '20:00' ),
		'langs' => array( 'English', 'العربية', 'Hindi', 'Malayalam', 'الإنجليزية', 'الهندية', 'الماليالامية' ),
	);
}

/** Store names, addresses, phones and map links as currently shown on the site (wp-admin > Sight Savers Content). */
function sso_book_data() {
	static $d = null;
	if ( null !== $d ) {
		return $d;
	}
	$d = sso_book_data_raw();
	if ( ! function_exists( 'sso_cv' ) ) {
		return $d;
	}
	$keys = array(
		'karama'   => array( 'karama_tel', 'wa', 'karama_map' ),
		'burjuman' => array( 'burjuman_tel', 'burjuman_mob', 'burjuman_map' ),
		'dip'      => array( 'dip_tel', 'dip_mob', 'dip_map' ),
	);
	foreach ( $d['store'] as $st => $v ) {
		$v[0] = sso_follow( $v[0], 'en' );
		$v[1] = sso_follow( $v[1], 'ar' );
		$v[2] = sso_follow( $v[2], 'en' );
		$v[3] = sso_follow( $v[3], 'ar' );
		if ( isset( $keys[ $st ] ) ) {
			list( $v[4], $v[5], $v[6] ) = array_map( 'sso_cv', $keys[ $st ] );
		}
		$d['store'][ $st ] = $v;
	}
	return $d;
}

/** 'Tuesday 8 December 2026' / 'الثلاثاء 8 ديسمبر 2026' (no locale files needed). */
function sso_book_date( $ymd, $ar ) {
	$t = strtotime( $ymd . ' 12:00:00 UTC' );
	if ( ! $ar ) {
		return gmdate( 'l j F Y', $t );
	}
	$days   = array( 'الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت' );
	$months = array( 'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر' );
	return $days[ (int) gmdate( 'w', $t ) ] . ' ' . gmdate( 'j', $t ) . ' ' . $months[ (int) gmdate( 'n', $t ) - 1 ] . ' ' . gmdate( 'Y', $t );
}

/* ---------- BD-16: bookings are saved, the team confirms or suggests another time ---------- */

const SSO_BK_TTL = 14 * DAY_IN_SECONDS; // email action links expire after about 14 days

/** Private post type: not public, not searchable, no front-end page. Admin menu "Bookings". */
add_action(
	'init',
	function () {
		register_post_type(
			'sso_booking',
			array(
				'labels'              => array(
					'name'          => 'Bookings',
					'singular_name' => 'Booking',
					'menu_name'     => 'Bookings',
					'all_items'     => 'All bookings',
					'edit_item'     => 'Booking',
					'search_items'  => 'Search bookings',
					'not_found'     => 'No bookings yet.',
				),
				'public'              => false,
				'publicly_queryable'  => false,
				'exclude_from_search' => true,
				'show_in_nav_menus'   => false,
				'show_in_rest'        => false,
				'show_ui'             => true,
				'menu_icon'           => 'dashicons-calendar-alt',
				'menu_position'       => 25,
				'supports'            => array( 'title' ),
				'rewrite'             => false,
				'query_var'           => false,
				'map_meta_cap'        => true,
				'capability_type'     => 'post',
				'capabilities'        => array( 'create_posts' => 'do_not_allow' ), // bookings only come from the form
			)
		);
	}
);

function sso_bk_statuses() {
	return array(
		'pending'   => 'Pending',
		'confirmed' => 'Confirmed',
		'suggested' => 'Another time suggested',
	);
}

/** Booking as an array (all post meta without the _sso_ prefix), or null. */
function sso_bk_get( $id ) {
	$p = get_post( $id );
	if ( ! $p || 'sso_booking' !== $p->post_type ) {
		return null;
	}
	$b = array( 'id' => $p->ID );
	foreach ( get_post_meta( $p->ID ) as $k => $v ) {
		if ( 0 === strpos( $k, '_sso_' ) ) {
			$b[ substr( $k, 5 ) ] = $v[0];
		}
	}
	return isset( $b['status'], $b['svc'], $b['store'] ) ? $b : null;
}

/** HMAC over booking ID, action and expiry with the site's secret salt. */
function sso_bk_sig( $id, $act, $exp ) {
	return hash_hmac( 'sha256', "sso_booking|{$id}|{$act}|{$exp}", wp_salt() );
}

/** Signed link for the team email: opens a review page (GET changes nothing). */
function sso_bk_link( $id, $act, $exp ) {
	return add_query_arg(
		array(
			'action' => 'sso_bk',
			'id'     => $id,
			'act'    => $act,
			'exp'    => $exp,
			'sig'    => sso_bk_sig( $id, $act, $exp ),
		),
		admin_url( 'admin-post.php' )
	);
}

/** Link for WP admin (nonce + capability instead of a signature). */
function sso_bk_admin_link( $id, $act ) {
	return add_query_arg(
		array(
			'action'   => 'sso_bk',
			'id'       => $id,
			'act'      => $act,
			'_wpnonce' => wp_create_nonce( "sso_bk_{$act}_{$id}" ),
		),
		admin_url( 'admin-post.php' )
	);
}

/** Who may act: a valid, unexpired signature for this booking + action, or a logged-in editor with a valid nonce. */
function sso_bk_auth( $id, $act ) {
	$r = wp_unslash( $_REQUEST ); // phpcs:ignore WordPress.Security -- checked right here.
	if ( isset( $r['sig'], $r['exp'] ) ) {
		$exp = $r['exp'];
		return is_string( $exp ) && is_string( $r['sig'] ) && ctype_digit( $exp ) && (int) $exp >= time() && hash_equals( sso_bk_sig( $id, $act, $exp ), $r['sig'] );
	}
	return isset( $r['_wpnonce'] ) && is_string( $r['_wpnonce'] ) && current_user_can( 'edit_post', $id ) && wp_verify_nonce( (string) $r['_wpnonce'], "sso_bk_{$act}_{$id}" );
}

/** 'Tuesday 8 December 2026, 10:30' (EN) / Arabic date + '، ' + time. */
function sso_bk_when( $ymd, $hm, $ar ) {
	return sso_book_date( $ymd, $ar ) . ( $ar ? '، ' : ', ' ) . $hm;
}

/** Suggested time as stored ('2026-12-09T17:00') in words, or ''. */
function sso_bk_new_time( $v, $ar ) {
	return preg_match( '/^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})$/', (string) $v, $m ) ? sso_bk_when( $m[1], $m[2], $ar ) : '';
}

/** Send HTML + plain-text AltBody (wp_mail clears AltBody before phpmailer_init, so it is set there). $m = array( subject, html, text ). */
function sso_bk_send( $to, $m, $reply_to ) {
	$alt = function ( $pm ) use ( $m ) {
		$pm->AltBody = $m[2];
	};
	add_action( 'phpmailer_init', $alt );
	$ok = wp_mail( $to, $m[0], $m[1], array( 'Content-Type: text/html; charset=UTF-8', 'Reply-To: ' . $reply_to ) );
	remove_action( 'phpmailer_init', $alt );
	return $ok;
}

/** The email frame used by every booking email (BD-15 design): eye mark + wordmark header, white card, red top rule. */
function sso_mail_frame( $ar, $title, $inner ) {
	$dir  = $ar ? 'rtl' : 'ltr';
	$al   = $ar ? 'right' : 'left';
	$font = $ar ? 'Tahoma,Arial,sans-serif' : 'Helvetica,Arial,sans-serif';
	$logo = get_template_directory_uri() . '/assets/img/eyemark.png';
	return '<!doctype html><html lang="' . ( $ar ? 'ar' : 'en' ) . '" dir="' . $dir . '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' . esc_html( $title ) . '</title></head>'
		. '<body style="margin:0;padding:0;background:#F4F2EF">'
		. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#F4F2EF"><tr><td align="center" style="padding:24px 12px">'
		. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" dir="' . $dir . '" style="max-width:600px;background:#ffffff;border-top:4px solid #961C31;font-family:' . $font . ';text-align:' . $al . '">'
		// header: the site's eye mark + wordmark (text stays readable if images are blocked)
		. '<tr><td style="padding:24px 28px 18px;border-bottom:1px solid #E6E2DD">'
		. '<img src="' . esc_url( $logo ) . '" width="48" height="20" alt="" style="display:inline-block;vertical-align:middle;border:0;width:48px;height:20px">'
		. '<span lang="en" dir="ltr" style="display:inline-block;vertical-align:middle;margin:0 10px;font-family:Helvetica,Arial,sans-serif;font-size:19px;font-weight:bold;letter-spacing:.2px;color:#1D242B">Sight Savers Optics</span>'
		. '</td></tr>'
		. $inner
		. '</table></td></tr></table></body></html>';
}

/**
 * Customer emails: array( subject, html, plain text ), same wording in both bodies, in the booking's language.
 * $kind: 'received' (on submit; a request, not confirmed), 'confirmed' (team pressed Confirm; the only email that says confirmed),
 * 'suggest' (team pressed Suggest another time; optional team message + suggested time).
 * $b = booking array (sso_bk_get, or the same keys on submit).
 */
function sso_book_customer_mail( $kind, $b ) {
	$ar    = 'ar' === $b['page_lang'];
	$d     = sso_book_data();
	$s     = $d['store'][ $b['store'] ];
	$sv    = $d['svc'][ $b['svc'] ][ $ar ? 1 : 0 ];
	$name  = $b['name'];
	$store = $s[ $ar ? 1 : 0 ];
	$addr  = $s[ $ar ? 3 : 2 ];
	$hrs   = isset( $d['hours'][ $b['store'] ] ) ? $d['hours'][ $b['store'] ] : '';
	$when  = sso_bk_when( $b['day'], $b['slot'], $ar );
	$site  = 'https://sightsaversoptics.ae/';
	$book  = sso_url( 'book', $ar ? 'ar' : 'en' );
	$t     = $ar ? array(
		'dear'  => "عزيزي/عزيزتي {$name}،",
		'h'     => 'الفرع الذي اخترته',
		'map'   => 'عرض على خرائط Google',
		'tel'   => 'الهاتف',
		'wa'    => 'واتساب',
		'hours' => 'ساعات العمل',
		'open'  => 'يفتح يومياً',
		'bye'   => 'مع أطيب التحيات،',
		'team'  => 'فريق سايت سيفرز للبصريات',
	) : array(
		'dear'  => "Dear {$name},",
		'h'     => 'Your chosen store',
		'map'   => 'View on Google Maps',
		'tel'   => 'Phone',
		'wa'    => 'WhatsApp',
		'hours' => 'Opening hours',
		'open'  => 'Open daily',
		'bye'   => 'Warm regards,',
		'team'  => 'The Sight Savers Optics Team',
	);
	$extra = array(); // array( heading, text ) blocks shown before the store
	if ( 'confirmed' === $kind ) {
		$subj = $ar ? "تأكيد موعدك في فرع {$store} – سايت سيفرز للبصريات" : "Your appointment at {$store} is confirmed – Sight Savers Optics";
		$ps   = $ar ? array(
			array( "شكراً لاختيارك سايت سيفرز للبصريات. يسعدنا إبلاغك بأن موعدك مؤكد لخدمة {$sv} يوم {$when} في فرع {$store}.", true ),
			array( 'إذا احتجت إلى تغيير موعدك أو إلغائه، يُرجى الاتصال بالفرع أو مراسلته عبر واتساب. نتطلع إلى رؤيتك.', false ),
		) : array(
			array( "Thank you for choosing Sight Savers Optics. We are pleased to let you know that your appointment is confirmed for {$sv} on {$when} at {$store}.", true ),
			array( 'If you need to change or cancel your appointment, please call the store or send us a WhatsApp message. We look forward to seeing you.', false ),
		);
		$t['h'] = $ar ? 'مكان موعدك' : 'Where to find us';
	} elseif ( 'suggest' === $kind ) {
		$subj = $ar ? "يُرجى اختيار موعد آخر في فرع {$store} – سايت سيفرز للبصريات" : "Please choose another time at {$store} – Sight Savers Optics";
		$ps   = $ar ? array(
			array( "شكراً لطلبك موعداً لخدمة {$sv} في فرع {$store}، {$when}.", false ),
			array( 'نعتذر، هذا الموعد غير متاح. نرجو منك التكرم باختيار موعد آخر.', true ),
		) : array(
			array( "Thank you for your appointment request for {$sv} at {$store}, {$when}.", false ),
			array( 'We regret that this time is not available. We kindly ask you to choose another time.', true ),
		);
		if ( '' !== (string) ( $b['msg'] ?? '' ) ) {
			$extra[] = array( $ar ? 'رسالة من فريقنا' : 'Message from our team', $b['msg'] );
		}
		$nt = sso_bk_new_time( $b['new_time'] ?? '', $ar );
		if ( '' !== $nt ) {
			$extra[] = array( $ar ? 'الموعد المقترح' : 'Suggested new time', $nt );
		}
		$ps2 = $ar ? array(
			array( ( '' !== $nt ? 'إذا كان الموعد المقترح يناسبك، يُرجى الرد على هذه الرسالة أو التواصل مع الفرع. ' : '' ) . 'يمكنك أيضاً اختيار موعد جديد من صفحة الحجز:', false, $book ),
			array( 'نعتذر عن أي إزعاج، ونتطلع إلى خدمتك.', false ),
		) : array(
			array( ( '' !== $nt ? 'If the suggested time suits you, please reply to this email or contact the store. ' : '' ) . 'You can also choose a new time on our booking page:', false, $book ),
			array( 'We apologise for any inconvenience and look forward to welcoming you.', false ),
		);
	} else {
		$subj = $ar ? "استلمنا طلب موعدك في فرع {$store} – سايت سيفرز للبصريات" : "Your appointment request at {$store} – Sight Savers Optics";
		$ps   = $ar ? array(
			array( "شكراً لاختيارك سايت سيفرز للبصريات. لقد استلمنا طلب موعدك لخدمة {$sv} في فرع {$store}، {$when}.", false ),
			array( 'هذا ليس موعداً مؤكداً بعد. سيتواصل معك فريقنا برسالة أو اتصال لتأكيد الموعد.', true ),
		) : array(
			array( "Thank you for choosing Sight Savers Optics. We have received your appointment request for {$sv} at {$store}, {$when}.", false ),
			array( 'This is not a confirmed appointment yet. Our team will message or call you to confirm the time.', true ),
		);
	}
	$ps2 = $ps2 ?? array();
	$ltr = $ar ? "\u{200E}" : ''; // keeps "+971 …" in order inside Arabic plain text

	// plain text
	$para_t = function ( $p ) {
		return $p[0] . ( isset( $p[2] ) ? "\n" . $p[2] : '' ) . "\n\n";
	};
	$text = "{$t['dear']}\n\n" . implode( '', array_map( $para_t, $ps ) );
	foreach ( $extra as $x ) {
		$text .= "{$x[0]}\n{$x[1]}\n\n";
	}
	$text .= implode( '', array_map( $para_t, $ps2 ) )
		. "{$t['h']}\n{$store}\n{$addr}\n{$t['map']}: {$s[6]}\n{$t['tel']}: {$ltr}{$s[4]}\n{$t['wa']}: {$ltr}{$s[5]}\n{$t['hours']}: {$t['open']}" . ( $hrs ? ( $ar ? '، ' : ', ' ) . $ltr . $hrs : '' ) . "\n\n"
		. "{$t['bye']}\n{$t['team']}\n{$site}\n";

	// HTML
	$e      = 'esc_html';
	$al     = $ar ? 'right' : 'left';
	$red    = '#961C31';
	$ink    = '#1D242B';
	$p      = 'margin:0 0 16px;font-size:16px;line-height:1.6;color:' . $ink;
	$row    = 'margin:0 0 6px;font-size:15px;line-height:1.5;color:' . $ink;
	$digits = function ( $n ) {
		return preg_replace( '/\D/', '', $n );
	};
	$num    = function ( $n, $href ) use ( $red ) {
		return '<a href="' . esc_url( $href ) . '" style="color:' . $red . ';text-decoration:none" dir="ltr">' . esc_html( $n ) . '</a>';
	};
	$para_h = function ( $x ) use ( $p, $e, $red ) {
		$body = $x[1] ? '<strong>' . $e( $x[0] ) . '</strong>' : $e( $x[0] );
		if ( isset( $x[2] ) ) {
			$body .= '<br><a href="' . esc_url( $x[2] ) . '" style="color:' . $red . ';text-decoration:underline" dir="ltr">' . $e( $x[2] ) . '</a>';
		}
		return '<p style="' . $p . '">' . $body . '</p>';
	};
	$box = function ( $inner ) use ( $al, $red ) {
		return '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#F8F5F2;border-' . $al . ':4px solid ' . $red . ';margin:0 0 16px"><tr><td style="padding:18px 20px">' . $inner . '</td></tr></table>';
	};
	$label = 'margin:0 0 6px;font-size:12px;letter-spacing:1px;text-transform:uppercase;font-weight:bold;color:' . $red;
	$mid   = '';
	foreach ( $extra as $x ) {
		// team message: escaped, line breaks kept; dir="auto" so a message in either language reads right
		$mid .= $box( '<p style="' . $label . '">' . $e( $x[0] ) . '</p><p dir="auto" style="margin:0;font-size:16px;line-height:1.6;color:' . $ink . '">' . nl2br( $e( $x[1] ) ) . '</p>' );
	}
	$html = sso_mail_frame(
		$ar,
		$subj,
		'<tr><td style="padding:28px 28px 8px">'
		. '<p style="' . $p . '">' . $e( $t['dear'] ) . '</p>'
		. implode( '', array_map( $para_h, $ps ) )
		. $mid
		. implode( '', array_map( $para_h, $ps2 ) )
		. '</td></tr>'
		// location block
		. '<tr><td style="padding:4px 28px 8px">'
		. $box(
			'<p style="' . $label . '">' . $e( $t['h'] ) . '</p>'
			. '<p style="margin:0 0 6px;font-size:22px;line-height:1.3;font-weight:bold;color:' . $ink . '">' . $e( $store ) . '</p>'
			. '<p style="' . $row . '">' . $e( $addr ) . '</p>'
			. '<p style="margin:0 0 14px;font-size:15px;line-height:1.5"><a href="' . esc_url( $s[6] ) . '" style="color:' . $red . ';text-decoration:underline">' . $e( $t['map'] ) . '</a></p>'
			. '<p style="' . $row . '">' . $e( $t['tel'] ) . ': ' . $num( $s[4], 'tel:+' . $digits( $s[4] ) ) . '</p>'
			. '<p style="' . $row . '">' . $e( $t['wa'] ) . ': ' . $num( $s[5], 'https://wa.me/' . $digits( $s[5] ) ) . '</p>'
			. '<p style="margin:0;font-size:15px;line-height:1.5;color:' . $ink . '">' . $e( $t['hours'] ) . ': ' . $e( $t['open'] ) . ( $hrs ? ( $ar ? '، ' : ', ' ) . '<span dir="ltr" style="white-space:nowrap">' . $e( $hrs ) . '</span>' : '' ) . '</p>'
		)
		. '</td></tr>'
		. '<tr><td style="padding:0 28px 28px">'
		. '<p style="margin:0;font-size:16px;line-height:1.6;color:' . $ink . '">' . $e( $t['bye'] ) . '<br>' . $e( $t['team'] ) . '<br><a href="' . $site . '" style="color:' . $red . '" dir="ltr">' . $site . '</a></p>'
		. '</td></tr>'
	);
	return array( $subj, $html, $text );
}

/** Booking details for the team (English): array( label => value ). */
function sso_bk_rows( $b ) {
	$d = sso_book_data();
	$r = array(
		'Name'                       => $b['name'],
		'Email'                      => $b['email'],
		'Mobile (WhatsApp)'          => $b['tel'],
		'Service'                    => $d['svc'][ $b['svc'] ][0],
		'Store'                      => $d['store'][ $b['store'] ][0],
		'Preferred time'             => sso_bk_when( $b['day'], $b['slot'], false ),
		'Language preference'        => $b['lang'],
		'Notes'                      => '' === $b['notes'] ? '-' : $b['notes'],
		'WhatsApp reminder the day before' => 'yes' === $b['remind'] ? 'Yes' : 'No',
		'Booking page'               => 'ar' === $b['page_lang'] ? 'Arabic (customer emails in Arabic)' : 'English (customer emails in English)',
	);
	if ( isset( $b['id'] ) ) {
		$r['Status'] = sso_bk_statuses()[ $b['status'] ];
		if ( '' !== (string) ( $b['msg'] ?? '' ) ) {
			$r['Message sent to customer'] = $b['msg'];
		}
		if ( '' !== sso_bk_new_time( $b['new_time'] ?? '', false ) ) {
			$r['Suggested new time'] = sso_bk_new_time( $b['new_time'], false );
		}
		if ( ! empty( $b['handled'] ) ) {
			$r['Handled'] = $b['handled'];
		}
	}
	return $r;
}

/** HTML table of booking details (escaped). */
function sso_bk_table( $b ) {
	$h = '<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:collapse;font-size:15px;line-height:1.5;color:#1D242B">';
	foreach ( sso_bk_rows( $b ) as $k => $v ) {
		$h .= '<tr><th scope="row" style="text-align:left;vertical-align:top;padding:7px 12px 7px 0;border-bottom:1px solid #E6E2DD;color:#5A6470;font-weight:normal;width:38%">' . esc_html( $k ) . '</th>'
			. '<td dir="auto" style="text-align:left;padding:7px 0;border-bottom:1px solid #E6E2DD">' . nl2br( esc_html( $v ) ) . '</td></tr>';
	}
	return $h . '</table>';
}

/** Team inbox email with the two action buttons. */
function sso_bk_team_mail( $b ) {
	$d    = sso_book_data();
	$sv   = $d['svc'][ $b['svc'] ][0];
	$st   = $d['store'][ $b['store'] ][0];
	$subj = "Booking request: {$sv} at {$st}";
	$exp  = $b['exp'];
	$ok   = sso_bk_link( $b['id'], 'confirm', $exp );
	$no   = sso_bk_link( $b['id'], 'suggest', $exp );
	$till = wp_date( 'j F Y', $exp );
	$btn  = 'display:inline-block;margin:0 10px 12px 0;padding:16px 26px;font-size:18px;font-weight:bold;line-height:1.2;text-decoration:none;border-radius:6px;font-family:Helvetica,Arial,sans-serif;';
	$note = "Nothing is sent to the customer until you press a button and then confirm on the page that opens. Links work until {$till}. You can also do this in WordPress: Bookings.";

	$text = "New booking request from the website (" . ( 'ar' === $b['page_lang'] ? 'Arabic' : 'English' ) . " booking page). Booking #{$b['id']}.\n\n";
	foreach ( sso_bk_rows( $b ) as $k => $v ) {
		$text .= "{$k}: {$v}\n";
	}
	$text .= "\nThe customer has been told this is a request, not a confirmed appointment.\n\n"
		. "Confirm booking (the customer is then emailed a formal confirmation):\n{$ok}\n\n"
		. "Suggest another time (you can add a message and a suggested time):\n{$no}\n\n{$note}\nReply to this email to write to the customer.\n";

	$html = sso_mail_frame(
		false,
		$subj,
		'<tr><td style="padding:24px 28px 8px">'
		. '<p style="margin:0 0 6px;font-size:12px;letter-spacing:1px;text-transform:uppercase;font-weight:bold;color:#961C31">New booking request · #' . (int) $b['id'] . '</p>'
		. '<p style="margin:0 0 16px;font-size:22px;line-height:1.3;font-weight:bold;color:#1D242B">' . esc_html( "{$sv} at {$st}" ) . '</p>'
		. sso_bk_table( $b )
		. '<p style="margin:16px 0 18px;font-size:15px;line-height:1.5;color:#1D242B">The customer has been told this is a request, not a confirmed appointment.</p>'
		. '<a href="' . esc_url( $ok ) . '" style="' . $btn . 'background:#11804A;color:#ffffff;border:2px solid #11804A">Confirm booking</a>'
		. '<a href="' . esc_url( $no ) . '" style="' . $btn . 'background:#ffffff;color:#961C31;border:2px solid #961C31">Suggest another time</a>'
		. '<p style="margin:6px 0 24px;font-size:14px;line-height:1.5;color:#5A6470">' . esc_html( $note ) . ' Reply to this email to write to the customer.</p>'
		. '</td></tr>'
	);
	return array( $subj, $html, $text );
}

/** Short "handled" note to the team inbox (plain text). */
function sso_bk_team_note( $b, $what ) {
	$d  = sso_book_data();
	$sv = $d['svc'][ $b['svc'] ][0];
	$st = $d['store'][ $b['store'] ][0];
	$subj = ( 'confirmed' === $what ? 'Confirmed by the team: ' : 'Another time suggested: ' ) . "{$sv} at {$st} – {$b['name']}";
	$body = ( 'confirmed' === $what
		? "Booking #{$b['id']} was confirmed by the team ({$b['handled']}).\nThe formal confirmation email was sent to the customer ({$b['email']}).\n\n"
		: "Booking #{$b['id']}: another time was suggested by the team ({$b['handled']}).\nThe \"please choose another time\" email was sent to the customer ({$b['email']}).\n\n" );
	foreach ( sso_bk_rows( $b ) as $k => $v ) {
		$body .= "{$k}: {$v}\n";
	}
	return wp_mail( sso_book_inbox(), $subj, $body, array( 'Reply-To: ' . $b['email'] ) );
}

/**
 * Apply an action to a pending booking and email the customer. Customer email first: if it fails, nothing changes.
 * Returns '' on success or an error message. Shared by the email-link page and WP admin.
 */
function sso_bk_apply( $id, $act, $msg = '', $new_time = '' ) {
	$b = sso_bk_get( $id );
	if ( ! $b || 'pending' !== $b['status'] ) {
		return 'This booking has already been handled. No email was sent.';
	}
	$u         = wp_get_current_user();
	$b['handled'] = wp_date( 'j F Y, H:i' ) . ( $u->exists() ? ' by ' . $u->display_name : ' via the email link' );
	if ( 'suggest' === $act ) {
		$b['msg']      = $msg;
		$b['new_time'] = $new_time;
	}
	$kind = 'confirm' === $act ? 'confirmed' : 'suggest';
	if ( ! sso_bk_send( $b['email'], sso_book_customer_mail( $kind, $b ), sso_book_inbox() ) ) {
		return 'The email to the customer could not be sent. The booking is still pending; please try again.';
	}
	$b['status'] = 'confirm' === $act ? 'confirmed' : 'suggested';
	foreach ( array( 'status', 'handled', 'msg', 'new_time' ) as $k ) {
		if ( isset( $b[ $k ] ) ) {
			update_post_meta( $id, '_sso_' . $k, wp_slash( $b[ $k ] ) );
		}
	}
	sso_bk_team_note( $b, $b['status'] );
	return '';
}

/** Standalone page (not the site layout) for the email links and admin actions. */
function sso_bk_render( $title, $inner, $code = 200 ) {
	status_header( $code );
	nocache_headers();
	header( 'Content-Type: text/html; charset=utf-8' );
	header( 'X-Robots-Tag: noindex, nofollow' );
	header( 'X-Frame-Options: DENY' ); // the Confirm button cannot be hidden inside another website
	header( 'X-Content-Type-Options: nosniff' );
	echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">'
		. '<title>' . esc_html( $title ) . ' – Sight Savers Optics</title><style>'
		. 'body{margin:0;background:#F4F2EF;font:16px/1.55 Helvetica,Arial,sans-serif;color:#1D242B}'
		. '.w{max-width:640px;margin:24px auto;background:#fff;border-top:4px solid #961C31;padding:24px 28px 28px}'
		. '.brand{font-weight:bold;font-size:19px;padding-bottom:14px;border-bottom:1px solid #E6E2DD;margin-bottom:20px;display:flex;align-items:center;gap:10px}'
		. 'h1{font-size:24px;line-height:1.3;margin:0 0 16px}.k{font-size:12px;letter-spacing:1px;text-transform:uppercase;font-weight:bold;color:#961C31;margin:0 0 6px}'
		. '.msg{padding:14px 16px;margin:0 0 18px;border-left:4px solid #11804A;background:#EEF7F1}.msg.err{border-color:#B3261E;background:#FCEDEC}'
		. 'label{display:block;font-weight:bold;margin:20px 0 6px}.hint{font-weight:normal;color:#5A6470;font-size:14px}'
		. 'textarea,input[type=datetime-local]{box-sizing:border-box;width:100%;font:16px/1.5 Helvetica,Tahoma,Arial,sans-serif;padding:10px 12px;border:1px solid #9AA3AD;border-radius:6px}'
		. 'textarea{min-height:140px;resize:vertical}'
		. '.b{display:inline-block;margin:22px 10px 0 0;padding:15px 24px;font-size:17px;font-weight:bold;border-radius:6px;border:2px solid #11804A;background:#11804A;color:#fff;cursor:pointer;text-decoration:none}'
		. '.b.alt{background:#fff;color:#961C31;border-color:#961C31}.b:focus-visible,a:focus-visible{outline:3px solid #1D242B;outline-offset:2px}'
		. 'a{color:#961C31}@media(max-width:600px){.w{margin:0;padding:20px 16px}}'
		. '</style></head><body><main class="w"><div class="brand"><img src="' . esc_url( get_template_directory_uri() . '/assets/img/eyemark.png' ) . '" width="48" height="20" alt="">Sight Savers Optics</div>'
		. $inner . '</main></body></html>'; // phpcs:ignore WordPress.Security.EscapeOutput -- $inner is built from escaped parts.
	exit;
}

/**
 * Review page for one booking: GET shows the details and a POST form; only POST changes anything.
 * admin-post.php?action=sso_bk&id=…&act=confirm|suggest + (exp & sig) or (_wpnonce, logged in).
 */
function sso_bk_page() {
	$r   = wp_unslash( $_REQUEST ); // phpcs:ignore WordPress.Security -- authorised by sso_bk_auth().
	$id  = isset( $r['id'] ) ? absint( $r['id'] ) : 0;
	$act = isset( $r['act'] ) && in_array( $r['act'], array( 'confirm', 'suggest' ), true ) ? $r['act'] : '';
	$b   = $id ? sso_bk_get( $id ) : null;
	if ( ! $b || ! $act || ! sso_bk_auth( $id, $act ) ) {
		sso_bk_render( 'Link not valid', '<p class="k">Booking</p><h1>This link is not valid or has expired.</h1><div class="msg err">Nothing was changed and no email was sent.</div><p>Open the booking in WordPress: <b>Bookings</b>, or ask the customer to book again.</p>', 403 );
	}
	$flash = '';
	if ( 'POST' === ( $_SERVER['REQUEST_METHOD'] ?? '' ) ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		$msg = isset( $r['msg'] ) && is_string( $r['msg'] ) ? mb_substr( sanitize_textarea_field( $r['msg'] ), 0, 2000 ) : '';
		$nt  = isset( $r['new_time'] ) && is_string( $r['new_time'] ) ? $r['new_time'] : '';
		if ( '' !== $nt && '' === sso_bk_new_time( $nt, false ) ) {
			$nt = '';
		}
		$err   = sso_bk_apply( $id, $act, $msg, $nt );
		$flash = '' === $err
			? '<div class="msg" role="status">' . ( 'confirm' === $act ? 'Booking confirmed. The formal confirmation email was sent to ' : 'Done. The “please choose another time” email was sent to ' ) . esc_html( $b['email'] ) . '.</div>'
			: '<div class="msg err" role="alert">' . esc_html( $err ) . '</div>';
		$b     = sso_bk_get( $id );
	}
	$st   = sso_bk_statuses()[ $b['status'] ];
	$keep = '';
	foreach ( array( 'id', 'act', 'exp', 'sig', '_wpnonce' ) as $k ) {
		if ( isset( $r[ $k ] ) && is_string( $r[ $k ] ) ) {
			$keep .= '<input type="hidden" name="' . $k . '" value="' . esc_attr( $r[ $k ] ) . '">';
		}
	}
	$keep .= '<input type="hidden" name="action" value="sso_bk">';
	$form  = '';
	if ( 'pending' === $b['status'] ) {
		$lang = 'ar' === $b['page_lang'] ? 'Arabic' : 'English';
		$form = 'confirm' === $act
			? '<form method="post">' . $keep . '<p>Press the button to confirm. The customer is then emailed a formal confirmation in ' . $lang . ' with the store address, map link, phone and WhatsApp.</p><button class="b" type="submit">Confirm booking</button></form>'
			: '<form method="post">' . $keep . '<p>The customer is emailed in ' . $lang . ', politely asking them to choose another time, with the booking page link and the store\'s phone and WhatsApp. Both fields are optional.</p>'
				. '<label for="sso-msg">Message to the customer <span class="hint">(optional, shown under “Message from our team”)</span></label>'
				. '<textarea id="sso-msg" name="msg" dir="auto" maxlength="2000" placeholder="e.g. We are fully booked on Tuesday morning. Would Wednesday at 5 pm suit you?"></textarea>'
				. '<label for="sso-nt">Suggested new time <span class="hint">(optional)</span></label>'
				. '<input id="sso-nt" type="datetime-local" name="new_time" min="' . esc_attr( wp_date( 'Y-m-d' ) ) . 'T00:00" step="1800">'
				. '<br><button class="b" type="submit">Send “Suggest another time” email</button></form>';
		$other = 'confirm' === $act ? 'suggest' : 'confirm';
		if ( isset( $r['sig'] ) ) {
			$other_url = sso_bk_link( $id, $other, (int) $r['exp'] );
		} else {
			$other_url = sso_bk_admin_link( $id, $other );
		}
		$form .= '<p style="margin-top:22px"><a href="' . esc_url( $other_url ) . '">' . ( 'confirm' === $act ? 'Suggest another time instead' : 'Confirm the booking as requested instead' ) . '</a></p>';
	} elseif ( '' === $flash ) {
		$flash = '<div class="msg" role="status">This booking has already been handled: <b>' . esc_html( $st ) . '</b>. No email was sent again.</div>';
	}
	$h1 = 'pending' !== $b['status'] ? 'Booking ' . strtolower( $st ) : ( 'confirm' === $act ? 'Confirm this booking?' : 'Suggest another time' );
	sso_bk_render( $h1, '<p class="k">Booking #' . (int) $id . ' · ' . esc_html( $st ) . '</p><h1>' . esc_html( $h1 ) . '</h1>' . $flash . sso_bk_table( $b ) . $form );
}
add_action( 'admin_post_nopriv_sso_bk', 'sso_bk_page' );
add_action( 'admin_post_sso_bk', 'sso_bk_page' );

/* ---------- WP admin: Bookings list ---------- */
add_filter(
	'manage_sso_booking_posts_columns',
	function () {
		return array(
			'cb'         => '<input type="checkbox">',
			'title'      => 'Name',
			'sso_svc'    => 'Service',
			'sso_store'  => 'Store',
			'sso_time'   => 'Time',
			'sso_status' => 'Status',
			'date'       => 'Received',
		);
	}
);
add_action(
	'manage_sso_booking_posts_custom_column',
	function ( $col, $id ) {
		$b = sso_bk_get( $id );
		if ( ! $b ) {
			return;
		}
		$d = sso_book_data();
		$v = array(
			'sso_svc'    => $d['svc'][ $b['svc'] ][0],
			'sso_store'  => $d['store'][ $b['store'] ][0],
			'sso_time'   => sso_bk_when( $b['day'], $b['slot'], false ),
			'sso_status' => sso_bk_statuses()[ $b['status'] ],
		);
		if ( 'sso_status' === $col ) {
			$c = array( 'pending' => '#8a5a00', 'confirmed' => '#11804A', 'suggested' => '#961C31' )[ $b['status'] ];
			echo '<strong style="color:' . esc_attr( $c ) . '">' . esc_html( $v[ $col ] ) . '</strong>';
			if ( 'suggested' === $b['status'] && '' !== sso_bk_new_time( $b['new_time'] ?? '', false ) ) {
				echo '<br>' . esc_html( 'Suggested: ' . sso_bk_new_time( $b['new_time'], false ) );
			}
		} elseif ( isset( $v[ $col ] ) ) {
			echo esc_html( $v[ $col ] );
		}
	},
	10,
	2
);
add_filter(
	'post_row_actions',
	function ( $actions, $post ) {
		if ( 'sso_booking' !== $post->post_type ) {
			return $actions;
		}
		unset( $actions['inline hide-if-no-js'], $actions['edit'] );
		$b   = sso_bk_get( $post->ID );
		$new = array();
		if ( $b && 'pending' === $b['status'] && current_user_can( 'edit_post', $post->ID ) ) {
			$new['sso_confirm'] = '<a href="' . esc_url( sso_bk_admin_link( $post->ID, 'confirm' ) ) . '">Confirm</a>';
			$new['sso_suggest'] = '<a href="' . esc_url( sso_bk_admin_link( $post->ID, 'suggest' ) ) . '">Suggest another time</a>';
		}
		return $new + $actions;
	},
	10,
	2
);
/* Every booking is private, so drop the "— Private" label and show the date as "Received". */
add_filter(
	'display_post_states',
	function ( $states, $post ) {
		return 'sso_booking' === $post->post_type ? array() : $states;
	},
	10,
	2
);
add_filter(
	'post_date_column_status',
	function ( $label, $post ) {
		return 'sso_booking' === $post->post_type ? '' : $label;
	},
	10,
	2
);
/* The edit screen shows the details read-only (bookings are not edited by hand). */
add_action(
	'add_meta_boxes_sso_booking',
	function ( $post ) {
		add_meta_box(
			'sso_bk_details',
			'Booking details',
			function ( $post ) {
				$b = sso_bk_get( $post->ID );
				if ( ! $b ) {
					return;
				}
				echo sso_bk_table( $b ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped inside.
				if ( 'pending' === $b['status'] ) {
					echo '<p><a class="button button-primary" href="' . esc_url( sso_bk_admin_link( $post->ID, 'confirm' ) ) . '">Confirm</a> <a class="button" href="' . esc_url( sso_bk_admin_link( $post->ID, 'suggest' ) ) . '">Suggest another time</a></p>';
				}
			},
			'sso_booking',
			'normal',
			'high'
		);
	}
);

/* ---------- form handler ---------- */

function sso_book_handle() {
	$ar  = isset( $_POST['page_lang'] ) && 'ar' === $_POST['page_lang']; // phpcs:ignore WordPress.Security.NonceVerification -- only picks the error language.
	$err = function ( $en, $ar_msg, $code = 400 ) use ( $ar ) {
		wp_send_json_error( array( 'msg' => $ar ? $ar_msg : $en ), $code );
	};
	// No nonce check: page caches serve expired nonces, which made real bookings fail, and the form is public (it acts for no
	// logged-in user). Instead: requests from another website are refused, plus honeypot, 10 requests an hour per IP address
	// and 5 bookings an hour per email address (each booking emails that address).
	$bare   = function ( $url ) {
		return preg_replace( '/^www\./', '', strtolower( (string) wp_parse_url( $url, PHP_URL_HOST ) ) );
	};
	$origin = isset( $_SERVER['HTTP_ORIGIN'] ) ? $bare( (string) wp_unslash( $_SERVER['HTTP_ORIGIN'] ) ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- only compared.
	if ( '' !== $origin && $bare( home_url() ) !== $origin ) {
		$err( 'Sorry, we could not send your request.', 'عذراً، تعذّر إرسال طلبك.', 403 );
	}
	$ip_key = 'sso_bk_rate_' . md5( isset( $_SERVER['REMOTE_ADDR'] ) ? (string) $_SERVER['REMOTE_ADDR'] : '' ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
	$hits   = (int) get_transient( $ip_key );
	if ( $hits >= 10 ) {
		$err( 'Too many requests. Please book on WhatsApp.', 'طلبات كثيرة. يُرجى الحجز عبر واتساب.', 429 );
	}
	set_transient( $ip_key, $hits + 1, HOUR_IN_SECONDS );
	$in = function ( $k ) {
		return isset( $_POST[ $k ] ) && is_string( $_POST[ $k ] ) ? trim( wp_unslash( $_POST[ $k ] ) ) : ''; // phpcs:ignore WordPress.Security -- sanitized per field below.
	};
	if ( '' !== $in( '_honey' ) ) {
		$err( 'Sorry, we could not send your request.', 'عذراً، تعذّر إرسال طلبك.' );
	}
	$d     = sso_book_data();
	$name  = sanitize_text_field( $in( 'name' ) );
	$email = sanitize_email( $in( 'email' ) );
	$tel   = sanitize_text_field( $in( 'tel' ) );
	$svc   = $in( 'svc' );
	$store = $in( 'store' );
	$day   = $in( 'day' );
	$slot  = $in( 'slot' );
	$lang  = $in( 'lang' );
	$notes = sanitize_textarea_field( $in( 'notes' ) );
	$rem   = 'yes' === $in( 'remind' );

	$ok_day = preg_match( '/^(\d{4})-(\d{2})-(\d{2})$/', $day, $m ) && checkdate( (int) $m[2], (int) $m[3], (int) $m[1] );
	if ( ! isset( $d['svc'][ $svc ], $d['store'][ $store ] ) || ! $ok_day || ! in_array( $slot, $d['slots'], true ) ) {
		$err( 'Please choose a service, a store, a day and a time.', 'يُرجى اختيار خدمة وفرع ويوم ووقت.' );
	}
	if ( isset( $d['only'][ $svc ] ) && $d['only'][ $svc ] !== $store ) {
		$err( 'Vision care services are available at our BurJuman store only.', 'خدمات العناية بالبصر متوفرة في فرع برجمان فقط.' );
	}
	// BD-17: no past day, and no slot on today that has already started (the stores are in Dubai).
	$dxb = new DateTime( 'now', new DateTimeZone( 'Asia/Dubai' ) );
	if ( $day < $dxb->format( 'Y-m-d' ) || ( $day === $dxb->format( 'Y-m-d' ) && $slot <= $dxb->format( 'H:i' ) ) ) {
		$err( 'That day or time has already passed. Please choose another time.', 'هذا اليوم أو الوقت قد مضى. يُرجى اختيار وقت آخر.' );
	}
	if ( $day > ( clone $dxb )->modify( '+31 days' )->format( 'Y-m-d' ) ) { // the page offers the next 14 days
		$err( 'Please choose a service, a store, a day and a time.', 'يُرجى اختيار خدمة وفرع ويوم ووقت.' );
	}
	// The name is printed in emails to the address given: no links in it.
	if ( '' === $name || mb_strlen( $name ) > 100 || preg_match( '#://|www\.|@#i', $name ) ) {
		$err( 'Enter your name.', 'أدخل اسمك.' );
	}
	$tel_d = preg_replace( '/[\s().\/-]/', '', $tel ); // the page sends +971501234567 or +<country><number> (assets/app.js)
	if ( strlen( $tel ) > 40 || ( ! preg_match( '/^(?:\+?971|0)?5\d{8}$/', $tel_d ) && ! preg_match( '/^(?:\+|00)[1-9]\d{7,14}$/', $tel_d ) ) ) {
		$err( 'Enter a UAE mobile, e.g. 050 123 4567, or a number starting with +.', 'أدخل رقم جوال إماراتي، مثل 050 123 4567، أو رقماً يبدأ بـ +.' );
	}
	if ( ! is_email( $email ) ) {
		$err( 'Enter your email address, e.g. name@example.com.', 'أدخل بريدك الإلكتروني، مثل name@example.com.' );
	}
	if ( ! in_array( $lang, $d['langs'], true ) ) {
		$lang = 'English';
	}

	$b = array(
		'name'      => $name,
		'email'     => $email,
		'tel'       => $tel,
		'svc'       => $svc,
		'store'     => $store,
		'day'       => $day,
		'slot'      => $slot,
		'lang'      => $lang,
		'notes'     => mb_substr( $notes, 0, 1000 ),
		'remind'    => $rem ? 'yes' : 'no',
		'page_lang' => $ar ? 'ar' : 'en',
		'status'    => 'pending',
		'exp'       => time() + SSO_BK_TTL,
	);
	// BD-17: the same request (email, name, day, slot, store) again within 30 minutes (double click, retry) reuses the pending booking; the team already has it.
	$dup = get_posts(
		array(
			'post_type'      => 'sso_booking',
			'post_status'    => 'private',
			'posts_per_page' => 1,
			'fields'         => 'ids',
			'date_query'     => array( array( 'column' => 'post_date_gmt', 'after' => gmdate( 'Y-m-d H:i:s', time() - 30 * MINUTE_IN_SECONDS ) ) ),
			'meta_query'     => array(
				array( 'key' => '_sso_email', 'value' => $email ),
				array( 'key' => '_sso_name', 'value' => $name ), // a parent may book two children into one slot
				array( 'key' => '_sso_day', 'value' => $day ),
				array( 'key' => '_sso_slot', 'value' => $slot ),
				array( 'key' => '_sso_store', 'value' => $store ),
				array( 'key' => '_sso_status', 'value' => 'pending' ),
			),
		)
	);
	if ( $dup ) {
		wp_send_json_success();
	}
	$mail_key  = 'sso_bk_mail_' . md5( strtolower( $email ) );
	$mail_hits = (int) get_transient( $mail_key );
	if ( $mail_hits >= 5 ) {
		$err( 'Too many requests. Please book on WhatsApp.', 'طلبات كثيرة. يُرجى الحجز عبر واتساب.', 429 );
	}
	set_transient( $mail_key, $mail_hits + 1, HOUR_IN_SECONDS );
	// 0) Save the booking (private, status pending).
	$meta = array();
	foreach ( $b as $k => $v ) {
		$meta[ '_sso_' . $k ] = wp_slash( $v );
	}
	$id = wp_insert_post(
		array(
			'post_type'   => 'sso_booking',
			'post_status' => 'private',
			'post_title'  => wp_slash( $name ),
			'meta_input'  => $meta,
		),
		true
	);
	$fail = array( 'Sorry, we could not send your request. Please try again, or book on WhatsApp.', 'عذراً، تعذّر إرسال طلبك. يُرجى المحاولة مرة أخرى، أو الحجز عبر واتساب.', 500 );
	if ( is_wp_error( $id ) || ! $id ) {
		$err( ...$fail );
	}
	$b['id'] = $id;

	// 1) Booking inbox (English, HTML with Confirm / Suggest another time buttons), Reply-To = customer.
	if ( ! sso_bk_send( sso_book_inbox(), sso_bk_team_mail( $b ), $email ) ) {
		wp_delete_post( $id, true ); // the team never heard of it, so let the customer retry without a duplicate
		$err( ...$fail );
	}
	// 2) Customer "request received" in the page language. Not a confirmed appointment; no reference number.
	// BD-17: the request reached the team, so a failed customer email still counts as success (an error here made people retry and book twice).
	sso_bk_send( $email, sso_book_customer_mail( 'received', $b ), sso_book_inbox() );
	wp_send_json_success();
}
add_action( 'admin_post_nopriv_sso_book', 'sso_book_handle' );
add_action( 'admin_post_sso_book', 'sso_book_handle' );
