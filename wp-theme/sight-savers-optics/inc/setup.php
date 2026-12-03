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

	// English: Home (front page) and one page per site page at /slug/.
	$home_id = $make( 'home', $all['en/index']['page_title'], 'templates/en-index.php', 0, 'home' );
	foreach ( $all as $id => $p ) {
		list( $lang, $key ) = explode( '/', $id );
		if ( 'en' === $lang && 'index' !== $key ) {
			$make( $key, $p['page_title'], 'templates/en-' . $key . '.php', 0, $key );
		}
	}
	// Arabic: home at /ar/, children at /ar/slug/.
	$ar_id = $make( 'ar', $all['ar/index']['page_title'], 'templates/ar-index.php', 0, 'ar' );
	if ( $ar_id ) {
		foreach ( $all as $id => $p ) {
			list( $lang, $key ) = explode( '/', $id );
			if ( 'ar' === $lang && 'index' !== $key ) {
				$make( $key, $p['page_title'], 'templates/ar-' . $key . '.php', $ar_id, 'ar/' . $key );
			}
		}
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
