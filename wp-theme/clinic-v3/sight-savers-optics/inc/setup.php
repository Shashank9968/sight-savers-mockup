<?php
defined( 'ABSPATH' ) || exit;
/**
 * One-time page setup when the theme is activated (Appearance > Themes > Activate).
 * Safe to run again: pages whose address already exists are left alone.
 */

function sso_setup_pages() {
	$all     = sso_pages();
	$created = array();
	$skipped = array();
	$ready   = 0;

	// Pretty permalinks are needed for /book/ and /ar/book/ style addresses.
	$perma = '';
	if ( '' === (string) get_option( 'permalink_structure' ) ) {
		global $wp_rewrite;
		$wp_rewrite->set_permalink_structure( '/%postname%/' );
		$perma = '/%postname%/';
	}

	$make = function ( $slug, $title, $template, $parent, $path ) use ( &$created, &$skipped, &$ready ) {
		$existing = get_page_by_path( $path );
		if ( $existing ) {
			if ( get_page_template_slug( $existing ) === $template ) {
				++$ready; // set up by an earlier activation
			} else {
				$skipped[] = '/' . $path . '/';
			}
			return $existing->ID;
		}
		$id = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_status'  => 'publish',
				'post_title'   => $title,
				'post_name'    => $slug,
				'post_content' => '',
				'post_parent'  => $parent,
				'meta_input'   => array( '_wp_page_template' => $template ),
			),
			true
		);
		if ( is_wp_error( $id ) ) {
			$skipped[] = '/' . $path . '/ (' . $id->get_error_message() . ')';
			return 0;
		}
		$created[] = '/' . $path . '/';
		return $id;
	};

	// Folder pages (stores/karama, tools/next-eye-test) nest under their folder's page. A folder without a page of its
	// own (tools) gets a placeholder page, so /tools/next-eye-test/ and /ar/tools/... work; the placeholder itself
	// forwards to the home page (see the template_redirect below).
	$folder = function ( $path, $parent ) {
		$existing = get_page_by_path( $path );
		if ( $existing ) {
			return $existing->ID;
		}
		$id = wp_insert_post(
			array(
				'post_type'   => 'page',
				'post_status' => 'publish',
				'post_title'  => ucfirst( basename( $path ) ),
				'post_name'   => basename( $path ),
				'post_parent' => $parent,
				'meta_input'  => array( '_sso_folder' => '1' ),
			),
			true
		);
		return is_wp_error( $id ) ? 0 : $id;
	};
	$tpl = function ( $lang, $key ) {
		return 'templates/' . $lang . '-' . str_replace( '/', '-', $key ) . '.php';
	};
	$keys = array_keys( $all );
	usort(
		$keys,
		function ( $a, $b ) {
			return substr_count( $a, '/' ) - substr_count( $b, '/' ); // parents before children
		}
	);

	// English: Home (front page) and one page per site page at /slug/ (or /folder/slug/).
	$home_id = $make( 'home', $all['en/index']['page_title'], 'templates/en-index.php', 0, 'home' );
	// Arabic: home at /ar/, children at /ar/slug/.
	$ar_id = $make( 'ar', $all['ar/index']['page_title'], 'templates/ar-index.php', 0, 'ar' );
	foreach ( $keys as $id ) {
		list( $lang, $key ) = explode( '/', $id, 2 );
		if ( 'index' === $key || ( 'ar' === $lang && ! $ar_id ) ) {
			continue;
		}
		$root   = 'ar' === $lang ? 'ar/' : '';
		$parent = 'ar' === $lang ? $ar_id : 0;
		if ( false !== strpos( $key, '/' ) ) {
			$dir    = dirname( $key );
			$parent = $folder( $root . $dir, $parent );
			if ( ! $parent ) {
				continue;
			}
		}
		$make( basename( $key ), $all[ $id ]['page_title'], $tpl( $lang, $key ), $parent, $root . $key );
	}

	// Static front page = Home, only if it is the site's Home page (ours or already using our template).
	$front = '';
	if ( $home_id && 'templates/en-index.php' === get_page_template_slug( $home_id ) ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', $home_id );
		$front = get_the_title( $home_id );
	}
	flush_rewrite_rules();

	update_option(
		'sso_setup_notice',
		array(
			'created' => $created,
			'skipped' => $skipped,
			'ready'   => $ready,
			'perma'   => $perma,
			'front'   => $front,
		),
		false
	);
}
add_action( 'after_switch_theme', 'sso_setup_pages' );

/* A theme update ("Replace current with uploaded") does not fire after_switch_theme: run the same setup once per
   theme version, so pages that are new in this version (store pages, tools, privacy ...) are created. */
add_action(
	'admin_init',
	function () {
		$v = (string) wp_get_theme( get_template() )->get( 'Version' );
		if ( current_user_can( 'manage_options' ) && get_option( 'sso_setup_version' ) !== $v ) {
			update_option( 'sso_setup_version', $v, false );
			sso_setup_pages();
		}
	}
);

/* Folder placeholder pages (/tools/, /ar/tools/) have no content of their own: forward to the home page. */
add_action(
	'template_redirect',
	function () {
		if ( is_page() && get_post_meta( get_queried_object_id(), '_sso_folder', true ) ) {
			$ar = 0 === strpos( (string) get_page_uri( get_queried_object_id() ), 'ar/' );
			wp_safe_redirect( sso_url( 'index', $ar ? 'ar' : 'en' ), 302 );
			exit;
		}
	}
);

/* Show the summary once, to an administrator. */
add_action(
	'admin_notices',
	function () {
		$n = get_option( 'sso_setup_notice' );
		if ( ! $n || ! current_user_can( 'manage_options' ) ) {
			return;
		}
		delete_option( 'sso_setup_notice' );
		echo '<div class="notice notice-success is-dismissible"><p><strong>' . esc_html__( 'Sight Savers Optics: page setup done.', 'sight-savers-optics' ) . '</strong></p>';
		/* translators: %d: number of pages */
		echo '<p>' . esc_html( sprintf( __( 'Pages created: %d.', 'sight-savers-optics' ), count( $n['created'] ) ) ) . '</p>';
		if ( $n['created'] ) {
			echo '<p><code>' . esc_html( implode( '  ', $n['created'] ) ) . '</code></p>';
		}
		if ( ! empty( $n['ready'] ) ) {
			/* translators: %d: number of pages */
			echo '<p>' . esc_html( sprintf( __( 'Already set up from an earlier activation: %d pages.', 'sight-savers-optics' ), $n['ready'] ) ) . '</p>';
		}
		if ( $n['skipped'] ) {
			echo '<p>' . esc_html__( 'Already existed, left unchanged (to use the site design, edit the page and pick the matching "Sight Savers" template):', 'sight-savers-optics' ) . ' <code>' . esc_html( implode( '  ', $n['skipped'] ) ) . '</code></p>';
		}
		if ( $n['front'] ) {
			/* translators: %s: page title */
			echo '<p>' . esc_html( sprintf( __( 'Front page set to "%s" (Settings > Reading).', 'sight-savers-optics' ), $n['front'] ) ) . '</p>';
		}
		if ( $n['perma'] ) {
			/* translators: %s: permalink structure */
			echo '<p>' . esc_html( sprintf( __( 'Permalinks set to "%s" (Settings > Permalinks).', 'sight-savers-optics' ), $n['perma'] ) ) . '</p>';
		}
		echo '</div>';
	}
);
