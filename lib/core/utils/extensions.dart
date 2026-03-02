// Utility extensions for common operations

extension DateTimeExtensions on DateTime {
  String toTimeString() {
    return '$hour:${minute.toString().padLeft(2, '0')}';
  }

  String toDateString() {
    return '$day/$month/$year';
  }

  String toRelativeTime() {
    final now = DateTime.now();
    final difference = now.difference(this);

    if (difference.inSeconds < 60) {
      return 'just now';
    } else if (difference.inMinutes < 60) {
      return '${difference.inMinutes}m ago';
    } else if (difference.inHours < 24) {
      return '${difference.inHours}h ago';
    } else if (difference.inDays == 1) {
      return 'yesterday';
    } else if (difference.inDays < 7) {
      return '${difference.inDays}d ago';
    } else {
      return toDateString();
    }
  }
}

extension StringExtensions on String {
  bool get isValidPhone {
    return RegExp(r'^\+?1?\d{9,15}$').hasMatch(replaceAll(RegExp(r'[^\d]'), ''));
  }

  bool get isValidEmail {
    return RegExp(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        .hasMatch(this);
  }

  String get initials {
    return split(' ')
        .take(2)
        .map((s) => s.isNotEmpty ? s[0].toUpperCase() : '')
        .join();
  }
}
