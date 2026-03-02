import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/services/user_service.dart';
import '../../../core/services/presence_service.dart';
import '../../../data/models/user_model.dart';

final userServiceProvider = Provider((ref) => UserService());
final presenceServiceProvider = Provider((ref) => PresenceService());

// Get user profile by ID
final userProfileProvider =
    FutureProvider.family<UserModel?, String>((ref, userId) async {
  final userService = ref.watch(userServiceProvider);
  return userService.getUserById(userId);
});

// Stream user profile (for real-time updates)
final userProfileStreamProvider =
    StreamProvider.family<UserModel?, String>((ref, userId) {
  final userService = ref.watch(userServiceProvider);
  return userService.getUserStream(userId);
});

// Get user presence (online/offline, last seen)
final userPresenceProvider =
    StreamProvider.family<Map<String, dynamic>, String>((ref, userId) {
  final presenceService = ref.watch(presenceServiceProvider);
  return presenceService.getUserPresence(userId);
});

// Search users
class UserSearchState {
  final List<UserModel> results;
  final bool isLoading;
  final String? error;

  UserSearchState({
    this.results = const [],
    this.isLoading = false,
    this.error,
  });

  UserSearchState copyWith({
    List<UserModel>? results,
    bool? isLoading,
    String? error,
  }) =>
      UserSearchState(
        results: results ?? this.results,
        isLoading: isLoading ?? this.isLoading,
        error: error ?? this.error,
      );
}

class UserSearchNotifier extends StateNotifier<UserSearchState> {
  final UserService _userService;

  UserSearchNotifier(this._userService) : super(UserSearchState());

  Future<void> searchByPhone(String phone) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final results = await _userService.searchUsersByPhone(phone);
      state = state.copyWith(results: results, isLoading: false);
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: e.toString(),
      );
    }
  }

  void clearResults() {
    state = UserSearchState();
  }
}

final userSearchProvider =
    StateNotifierProvider<UserSearchNotifier, UserSearchState>((ref) {
  final userService = ref.watch(userServiceProvider);
  return UserSearchNotifier(userService);
});
